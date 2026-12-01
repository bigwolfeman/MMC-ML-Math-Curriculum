# Deferred stage repairs — post-full-run queue

**Created 2026-07-29. This is the tracking document.** One entry per work item.
Update `Status:` as work lands; do not delete entries.

---

## Policy (maintainer ruling, 2026-07-29)

> **Run every stage to completion first. Repair afterwards.**

Everything in this queue is a defect we know about, have measured, and are
**deliberately not fixing yet** — because touching a generator changes the data
distribution, and the priority right now is getting a complete pass over the
whole curriculum.

### How this relates to the 2026-07-24 remediation ledger

`Ai-notes/07-24-2026/Curriculum-Trace-Audit/03-remediation-ledger.md` is built
on a **frontier-aware, fix-ahead-of-training** policy: stages behind the run are
frozen debt, stages ahead should be fixed *before* training arrives, and there
is a clock.

**The 2026-07-29 ruling supersedes that urgency for anything landing here.** The
clock argument assumed we were racing the frontier. We are now choosing to let
the frontier pass over known-imperfect stages on purpose, to get the full run.

Consequence, and it is the important one:

> **A stage in this queue produced training data whose accuracy is not evidence
> of learning.** Same reading caveat CLAUDE.md already applies to bands 29,
> 57–62 and 71–84. Do not gate progression or claim capability on a queued
> stage.

The 07-24 ledger stays authoritative for its own ~35 items. This doc is for
what we find *from here on*, plus in-code deferrals that had no home.

### What belongs here vs. elsewhere

| Kind | Goes |
|---|---|
| Defect found after 2026-07-29, deferred past the full run | **here** |
| In-code `KNOWN ISSUE (deferred, …)` comment with no tracking doc | **here** (leave the comment; add a pointer) |
| Item already in the 07-24 ledger | there — do not copy |
| Corpus-wide defect classes (leak/ceremony/guessable counts) | CLAUDE.md — do not copy |
| Something actually wrong *right now* that blocks a run | not deferred; fix it |

### Before repairing anything in this queue

1. **Re-measure.** Every number below is dated. Generators move.
2. **Check the frontier** (`curriculum/stage` in the live wandb run).
3. **Correctness gate is not enough.** Certification proves the answer is right,
   not that the trace derives it. Every entry here is certified-correct already.
   The gate to write is a *learnability* gate.

---

## Entry format

```
### D-n — one-line title
Stages:   the substages affected
Files:    file:line
Status:   QUEUED | IN PROGRESS | DONE (sha) | DECLINED (who, date)
Severity: how it hurts training, concretely
Evidence: what was measured, when, how
Fix:      the shape of the repair
Gate:     the test that keeps it fixed
```

---

# Queue

### D-1 — 38/39/40 affirmative lanes affirm ∀-claims from O(1) evidence

**Stages:** 38.2, 38.3, 38.4, 38.5, 38.6, 38.9, 38.13, 39.8, 39.14, 40.1, 40.4,
40.8 — **12 stages, 5 distinct builders** (40.1/40.4/40.8 reuse
`_b_subgroup`/`_b_hom`/`_b_ideal`).

**Files:**
- `generators/abstract_algebra/groups.py:238` (axiom_audit positive, 38.2–38.6)
- `generators/abstract_algebra/groups.py:363` `_b_subgroup` (38.9, 40.1)
- `generators/abstract_algebra/groups.py:445` `_b_hom` (38.13, 40.4)
- `generators/abstract_algebra/rings.py:293` `_b_ideal` (39.8, 40.8)
- `generators/abstract_algebra/rings.py:518-528` `_b_ring_hom` (39.14)

**Status:** **DONE 2026-08-01 (working tree, uncommitted).**

> ### CORRECTION — this entry's severity claim is wrong for 2 of the 5 lanes
>
> Re-measured at 4,000 draws per builder by replaying each builder's own
> negative loop and asking how many negatives would still pass the checks the
> AFFIRMATIVE lane renders:
>
> | lane | stages | negatives passing the affirmative checks | after |
> |---|---|---|---|
> | `_b_ring_hom` (1,1) probe | 39.14 | **71.1%** | **0.0%** |
> | `_b_hom` (1,2) probe | 38.13, 40.4 | **49.7%** | **0.0%** |
> | `_b_axiom_audit` 3 probes | 38.2-38.6 | **42.2%** | **0.0%** |
> | `_b_subgroup` | 38.9, 40.1 | **0.0%** | 0.0% |
> | `_b_ideal` | 39.8, 40.8 | **0.0%** | 0.0% |
>
> **The doc's 71.9% for 39.14 is confirmed** (71.1%). But the entry says all five
> lanes "conclude a universal from a bounded number of probes", and that is
> **false for `_b_subgroup` and `_b_ideal`** — read as mathematical claims they
> are false on 100% of the generator's own negatives, so those two were never
> reward-hackable.
>
> They were still broken, for the *other* reason this entry names: **the
> evidence was not rendered in checkable form.** 39.8 emitted
> `eval: r·a mod n∈S ∀r ✓` without computing a single product and then
> `check: additive subgroup + absorption ✓`, a constant English string with zero
> instance content; 38.9 closed with `qed: closure,identity,inverse hold`, a
> restatement of its own conclusion. Both repaired anyway.

**Repair shape (the 39.6 template, all five lanes).** Both branches now open on
the **same disclosed decision statistic**, then split:

```
39.14 affirmative                          39.14 negative
gate: 21 mod 7=0 → 7∣21 ✓                  gate: 12 mod 4=0 → 4∣12 ✓
eval: D={x: f(x)≠x mod 7}=∅                eval: D={x: f(x)≠x mod 4}={2;7}
use:  quotient_map: (7)⊴Z_21 → x↦x mod 7   wit:  f(1+1)=3≠2=f(1)+f(1)
check: D=∅ → f=x mod 7 ✓                   check: 3≠2 ✓
```

**Verified here, not taken on report:** answers, `problem_type`s and
`cert_payload`s are **byte-identical over 6,900 samples** before and after the
merge — only traces and questions moved, so the certification surface is
untouched and no oracle change was needed. Worst-case tokens across all 46
stages **332 → 289**; nothing near 512.

**Gate. SHIPPED:** `tests/generators/test_affirmative_lanes_discriminate.py`, 58
cases. **It binds before it grades** — every evidence line it checks must appear
verbatim in the affirmative traces first, and only then is asserted to FAIL on
the generator's own negatives; plus a vacuity guard that the same lines hold on
positives. Falsified here against HEAD: **58 failed → 58 passed** on restore.

> **The agent threw away its own first draft of this gate as theater**: it graded
> a hardcoded predicate rather than the rendered trace, so 12 of its cases passed
> against broken code. Worth remembering — a discrimination test that does not
> bind to the actual trace is testing itself.

**Residual, deliberate and worth a ruling:** `eval: D=∅` is still a one-line
summary of an O(n)/O(n²) scan. It is a large improvement — it is the *hypothesis
of a cited theorem* rather than the conclusion, and it is checkable by reading
the question — but it is **not a line-by-line derivation**. Rendering the scan
costs ~n lines and does not fit under 512 here. **If that does not meet the
no-magic-jumps bar, this belongs at a larger stage.**

Also flagged, not fixed: `assembly.py`'s four builders still duplicate their
instance payload (40.10 CRT now the band's worst at 17.1 duplicated tokens), and
the band uses bare `mod` rather than `generators/CLAUDE.md`'s mandated `\bmod` —
an existing file-wide convention that was matched rather than widened.

**Severity (as found).** The verdict lanes are sound in the *negative* direction — one
counterexample refutes a ∀-claim, and the `wit:`/`check:` pairs render a real
witness. The **affirmative** direction is unsound: it concludes a universal from
a bounded number of probes, or asserts the universal outright. The model has no
rendered path from the given data to the affirmative verdict, so the cheapest
way to fit the affirmative half is to guess it from surface statistics of the
instance. That is memorization recruitment — precisely what the SNR model says
costs us the WGS→SGS transition.

| Stage(s) | what the affirmative lane renders | claim being affirmed |
|---|---|---|
| 38.2–38.6 | 3 probes: identity, one inverse pair, one assoc triple | group axioms over n³ triples |
| 38.9, 40.1 | `a+a≡…∈H ✓`, `−a≡…∈H ✓` at a single `a` | closure over \|H\|² pairs |
| 38.13, 40.4 | one probe, then `use: hom_law "f(a+b)=f(a)+f(b) ∀ ✓"` | **the ∀ itself, asserted** |
| 39.8, 40.8 | `eval: r·a mod n∈S ∀r ✓`, then `check: "additive subgroup + absorption ✓"` | **the ∀ itself, asserted; check is a constant English string** |
| 39.14 | 2 probes at the fixed representative (1,1) | all n² pairs |
| **39.6** | **`use: prime → every nonzero is a unit`, `check: \|units\|=n−1 ✓`** | **structural — SOUND, this is the template** |

**Evidence (measured 2026-07-29).** For 39.14, replicated the builder's own
negative-draw loop and asked how many of the non-homomorphisms it actually emits
would still pass the exact `(1,1)` check the affirmative lane renders:

```
  Z_24→Z_4 : 348/400 = 87%      <- the sampled instance
  Z_18→Z_6 : 336/400 = 84%
  Z_20→Z_4 : 333/400 = 83%
  ...
  TOTAL    : 4601/6400 = 71.9%
```

So ~7 times in 8 the rendered evidence is equally consistent with the opposite
answer. `(1,1)` is the weakest available probe: `f(1·1)=f(1)·f(1)` reduces to
`f(1)=f(1)²`, true whenever `f(1)∈{0,1}`.

Also measured: trace shape is decided by the verdict (600 draws → 309× `given→
goal→route→wit→check→answer`, 291× `given→goal→route→eval→eval→check→answer`).
**This is NOT a trace-shape non-determinism** — the full mapping table is in the
question, so the verdict and therefore the shape are uniquely determined. It is
a *magic jump*: choosing `eval` vs `wit` at `<|3|>` requires an O(n²) scan (576
pairs for Z_24) that is rendered nowhere.

The remaining four lanes were **read, not measured**. 38.13 and 39.8 need no
measurement — `∀ ✓` is an assertion on its face. 38.2–38.6 and 38.9 should be
measured the same way as 39.14 before repair.

**How it got this way** (both dated 2026-07-26, both documented in-file): the
prior affirmative lanes were single `use:` lines asserting all axioms with no
derivation, and were replaced with "genuine spot-checks." The repair fixed
ceremony (the trace body now varies) without fixing soundness.

**Fix.** Follow 39.6: cite the theorem that *makes* the claim true, then check
one consequence of it. For 39.14 that is

```
gate:  4∣24 ✓
use:   quotient_map, (4) ⊴ Z_24 → f = canonical Z_24 → Z_24/(4) ≅ Z_4
check: f(1)=1, f(4)=0 ✓
```

which is short, deterministic, implies the claim, and dissolves the magic jump —
both branches can then open with the same disclosed test (`d∣n`) before
splitting.

**Gate.** A discrimination test, not a correctness test: for each affirmative
lane, assert that the rendered check lines FAIL on the generator's own negative
draws. That is the property "the shown work supports the verdict," and it is
exactly what today's traces do not have.

---

### D-2 — `_spin` prints the instance data twice when `q_core` already embeds it

**Stages:** **band-wide — it was 46/46 stages in 100% of draws.** Confirmed
39.14 was merely the worst case.

**Status:** **DONE 2026-08-01 (working tree, uncommitted).** Measured at 400
draws x 46 stages with the real tokenizer:

| | before | after |
|---|---|---|
| stages with a repeated token block | **46/46, every draw** | 4 (all `assembly.py` or intrinsic) |
| mean question | 47.6 tok | **37.7 (−20.8%)** |
| mean duplicated block | 9.4 tok (**19.8%**) | **2.4 (6.3%)** |
| 39.14 (worst) | 101.0 tok, 32.1 dup | **60.1 tok, 10.8 dup (−40.5%)** |

Fixed the preferred way: every `q_core` in both files is now **data-free**, so
`surface` is the single source of the instance, and the `_spin` docstrings carry
that contract. The residual duplication is **not** a `_spin` defect — it is
periodicity inside the payload itself (a mod-`d` reduction table repeats by
construction; `f:Z_n→Z_d, f(x)=x mod d` names `d` twice).

**This is what paid for D-1.** D-1's repair adds derivation lines; the D-2 saving
more than covered them, which is why the band's worst case went *down* (332 →
289) while the traces got longer.

**Files:** `generators/abstract_algebra/rings.py:49-60` (`_spin`), with
`:546` (`q_core`) and `:513` (`surface`) as the confirmed collision.
`generators/abstract_algebra/groups.py:58` — both repaired.

**REMAINDER CLOSED 2026-08-01 (working tree, uncommitted).**
`generators/abstract_algebra/assembly.py:54` was the same shape and is now
repaired the same way — all four of its builders return a data-free `q_core`.
Measured 400 draws x 12 stages, longest repeated contiguous token block in the
question under the real augmented tokenizer:

| stage | before | after |
|---|---|---|
| **40.10 (CRT, band worst)** | 17.1 / 61.1 tok (27.9%) | **3.7 / 50.1 (7.5%)** |
| 40.12 | 9.2 / 63.2 (14.5%) | **1.1 / 44.7 (2.5%)** |
| 40.11 | 3.8 / 24.6 (15.5%) | **1.1 / 23.8 (4.6%)** |
| 40.7 | 3.2 / 29.0 (11.0%) | **2.2 / 27.6 (7.9%)** |
| band mean (12 stages) | 4.4 / 38.0 (11.5%) | **2.3 / 35.4 (6.4%)** |
| four own builders only | 8.3 | **2.0** |

Worst-of-400 through the real spin+format path fell too: 40.12 286 → 267,
40.10 228 → 215, 40.7 143 → 141, 40.11 176 → 175 (ceiling 512). Certification
is byte-identical before and after — 40.7/40.10/40.11 `C2_PROOF_LEAF` 400/400,
40.12 `C3_PROOF_ASSEMBLY` 400/400, `poisoned=0` on both sides (the oracles read
`cert_payload`, not the question).

The residual is intrinsic, not a `_spin` defect: 40.7's `Z_n, |Z_n|=n` names the
group twice by construction and 40.10's two congruences necessarily repeat `x≡`
and `(mod`. The band mean is additionally dragged by 40.3/40.4/40.6, whose
builders are IMPORTED from `groups.py`.

**Gate:** `tests/generators/test_assembly_40_question_dedup.py` — digit
disjointness between `q_core` and `surface` for all 12 builders, plus a
groundedness half asserting every numeral in the trace's `given:` line is still
readable off the composed question (de-duplication must not delete
*information*). Mutation-verified failing on all four pre-repair builders.

**NOT done — `\bmod` notation.** `src/olympiad_data/generators/CLAUDE.md`
mandates `\bmod`; bands 38/39/40 emit bare `mod` on **31 of 46 stages**. No
certification oracle parses it (`grep -rn bmod src/olympiad_data/certification/`
→ zero hits; `oracles/abstract_algebra.py` recomputes from `cert_payload`), so
the oracle constraint is satisfied — but fixing `assembly.py` **alone** is worse
than leaving it: 40.1/40.2/40.3/40.4/40.8 take their builders from
`groups.py`/`rings.py` and would keep bare `mod`, splitting one band across two
notations for the same operator. It also breaks
`tests/generators/test_set_notation_dedupes.py:140`, which regexes
`(\d+)·j mod (\d+)∈\{…\}` against 40.11's trace line. This needs one sweep over
all three generator files plus that regex — filed as its own item.

**Severity (as found).** Token waste in the question, which competes with the derivation
for the 512-token ceiling (truncation is right-side, so overrun eats the
`<|A|>` block first — see memory `token-budget-answer-truncation`).

**Evidence (2026-07-29).** `_spin` composes `f"{q_core} … {surface}."`. For
39.14, `q_core` already contains `f={_set_list(m)}` and `surface` repeats it.
Measured over 600 draws: mean question 101 tokens, of which the mapping table is
32 — **printed twice**. The sampled Z_24 question is 137 tokens to say
"f = x mod 4":

```
Work the finite case. Is f:Z_24→Z_4 given by f=[0,1,2,3,…,2,3] a ring
homomorphism? Setup: f:Z_24→Z_4, f=[0,1,2,3,…,2,3].
```

40.11 escapes this only because its `q_core` carries no data.

**Fix.** Either have builders return a data-free `q_core` (letting `surface` be
the single source of the instance), or have `_spin` drop `surface` when it is
already a substring of `q_core`. The first is cleaner; the second is one place.

**Gate.** Assert no rendered question contains the same instance payload twice.

---

### D-3 — 24.4 answer leak into `given:`

**Stages:** 24.4
**Files:** `generators/proof_machinery_atoms_refute.py:154` (the KNOWN ISSUE
docstring; leave it, it is the primary record)
**Status:** **DONE 2026-08-01 (working tree, uncommitted).**

> ### The `given:` leak was the SMALLER half — the question stated a FALSE equation
>
> All eight question templates also stated the answer, **and stated it wrong**:
>
> ```
> Q: Certify each rewrite edge of (a+8b)^2-(a-8b)^2=48ab as a polynomial identity.
> A: 4*8*a*b
> ```
>
> `4{k}ab` juxtaposes the literal `4` and the literal `k` with no operator, so
> k=8 renders **`48ab`** where the identity gives **`32ab`**. **Every draw asked
> the model to certify a false equation and then rewarded a different answer.**
>
> This is CLAUDE.md's *"24.4 questions strip the `*`, rendering `4*12*a*b` as
> `412ab`"* item — filed there as a cosmetic rendering nit. It is a
> **correctness bug**, and certification never saw it because the oracle reads
> the trace, not the question. **CLAUDE.md's bullet should be updated to say so.**

Repaired: `given:` states the LHS only, and all 8 templates name the *procedure*
("assemble the forward rewrite chain that expands … to a single monomial")
without the result. `check: rewrite_chain target=…` and both `rewrite:` edges are
untouched — that is the oracle's certifying surface, and it states the target
*after* the derivation has produced it.

**Verified in the main tree, 1,500 draws at difficulty 1.0:** 0 false equations
in any question, 0 draws with the answer appearing in the question, 88 distinct
questions, 11 distinct answers. Agent measurement at 20,000 draws: **0
collisions**, modal 9.4%, certification **200/200 C2_proof_leaf**, tokens 281 →
273.

**Groundedness was checked explicitly**, because the standing hazard is that
removing a leak leaves the stage ungrounded — that failure mode is recorded in
D-11 and D-15 and is worse than the leak.

**Severity.** `given:` states `"{expand_lhs} = {target}"`, handing the model the
derived RHS `4*k*a*b` — which is also the 10×-weighted answer — as an input
premise. A copy circuit reproduces the answer without the two-step expansion the
substage teaches. Same family as 25.4's NNF leak, lower stakes because the RHS
is a well-known identity.

**Fix.** Strip the `= {target}` clause: `given: statement="{expand_lhs}";
goal=expand`, so the model must produce `4*k*a*b` from the rewrite edges.

**Gate.** Exact-question→answer collision test on the stage (see memory
`proof-band-answer-leak-24-4` for the broader taxonomy).

**Note:** the docstring asks that this be mentioned once per session and not
harped on. Filing it here discharges that — mention it once, then point at this
entry.

---

### D-4 — stage-64 v3 vocab map needs re-baselining

**Files:** `tests/vocab/test_runtime_vocab_resolver.py` (3 failing tests);
cause is in `generators/geometry/radian_bridge.py`
**Status:** **RESOLVED — verified green 2026-08-01.**
`./.venv/bin/python -m pytest tests/vocab/test_runtime_vocab_resolver.py -q`
-> **7 passed**. The three failures were closed by the `{{FIND_QUERY}}` /
`radian_bridge.py` work already sitting in the working tree; both that generator
and the test file carry uncommitted edits. No re-baselining decision was ever
needed from the maintainer. Left here rather than deleted so the "currently red" note
below is not read as still true.

**Severity.** Three tests fail in the working tree today, unrelated to any
abstract-algebra work (verified 2026-07-29 by stashing unrelated edits and
re-running — identical failures). They are noise on every full-suite run, which
is how real regressions get missed.

**Evidence.** `test_stage64_audit_against_v3_finds_theta_only` expects
`missing_full_ids == (33447,)` (θ only) and gets 9 more ids starting `(246, 655,
22…)`. The `{{FIND_QUERY}}` fix in the tree made the raw template the final
text, so real spun prose now reaches the audit surface and brings new token ids
with it.

**Fix.** Decide whether to re-baseline the v3 map (append-only child) or narrow
the test's expectation. This is a real decision — see memory
`morph-vocab-map-v3-migration`. **the maintainer's call, not an agent's.**

**Gate.** The three tests, green.

---

### D-5 — pointer: pre-existing defect classes already documented elsewhere

Not repeated here. Before working this queue, read:

- **CLAUDE.md → "KNOWN CURRICULUM DEFECTS"** — the re-measured 2026-07-26 counts
  (ceremony 25, answer-leak 77, guessable 97, single-answer 6, trace-shape
  non-determinism 31) and the named correctness bugs: 68.6 `max_cut`
  self-contradiction, band 29 wrong theorem on refuted draws, 24.4 `412ab`,
  44.4/44.6/45.2/45.6 negative squared quantity with a ✓, the `check:` lines
  verifying a different instance (15.8/15.9/15.12/15.14) and band 21's total
  absence of independent verification across 300 `check:` lines.
- **`Ai-notes/07-24-2026/Curriculum-Trace-Audit/03-remediation-ledger.md`** —
  ~35 tracked items with gates.
- ~~**`language/banks/queries.py`** — position-unaware query banks~~ **FIXED,
  verified 2026-07-29 — do not re-raise.** Both halves are closed:
  - *Casing.* `spinner.py:60 _position_aware_variant` is the single choke point
    every `{{SLOT}}` substitution passes through and it settles the case from
    the **rendered** prefix, so a bank's stored casing cannot leak. A bank
    author cannot reintroduce the bug by adding a differently-cased entry.
  - *Doubled prepositions.* `CONVERT_QUERY` no longer contains
    `"Turn into"`/`"Represent as"`; the bank carries a comment explaining why
    entries must be preposition-free and pointing at the correct two-part
    pattern (`SLOPE_INTERCEPT_QUERY` + `SLOPE_INTERCEPT_TARGET`).
  - *Measured.* Static sweep of **1,008 `{{SLOT}}` call sites against 29 query
    banks (223 entries): 1 collision, and it is a docstring in
    `language/__init__.py`, not a generator.* Rendered sweep of 6,376 spun
    questions in bands 12-84 flagged 120 (1.9%) doubled prepositions; hand-check
    of one per band found them to be legitimate parallel structure
    (`"$f(n)=n/2$ for even $n$ and $f(n)=3n+1$ for odd $n$"`) with 3 genuine
    awkward templates (60.2.2, 61.1, 62.1) that are grammatical, not broken.

  The residual query-bank defect that *is* real is a different one — see **D-6**.

---

### D-6 — `{{SOLVE}}` is not a registered bank; four stages ship the literal marker

**Stages:** 5.6, 6.9, 6.10, 6.11 — **100% of questions on all four.**

**Files:**
- `generators/algebra/inequalities.py` (5.6 `inequality_linear_5f`, 6.9
  `inequality_quadratic_6i`)
- `generators/algebra/absolute_value.py:96,341` (6.10 `absolute_value_eq_6j`,
  6.11 `absolute_value_ineq_6k`)
- `language/banks/queries.py` — the bank is named `SOLVE_QUERY`; these call
  sites emit `{{SOLVE}}`.

**Status:** **DONE 2026-08-01 (working tree, uncommitted).** All four call sites
now emit `{{SOLVE_INEQUALITY_QUERY}}` (5.6/6.9/6.11) or `{{SOLVE_QUERY}}` (6.10,
an equation not an inequality) — both are registered banks. The call-site change
was taken rather than an alias, per the reasoning below. Repo-wide surviving
markers in spun questions: **0**.

**The sweep found 20 MORE unregistered slot names**, on 22 generators
(`{{COMPUTE}}`, `{{SIMPLIFY}}`, `{{FIND_VOLUME}}`, `{{EVALUATE}}`, … and
`{{COMPUTER_LOG}}`, which is a typo of `{{COMPUTE_LOG}}` — itself also
unregistered). **All 22 sit on the `-2` quarantine sentinel and none is named by
any substage config**, so the 2026-07-29 claim that `{{SOLVE}}` was the only one
reaching training data is CONFIRMED by measurement rather than by source grep.
They are dead code, not corpus defects. They are **not fixed** — several place
the slot in front of a sentence that already has its own verb
(`{{TRANSFORM}} Reflect $(x,y)$ across the $x$-axis.`), so a mechanical remap
would produce ungrammatical questions, and the payoff on unreachable code is
nil. Filed as **D-17** below.

**Severity.** `WordSpinner` substitutes a marker only when the slot name is a
key of `PHRASE_BANKS`. An unregistered name is counted in `_missing_count` and
then **left in the string verbatim** — it is not stripped. So the trained
question text is literally:

```
{{SOLVE}} $3x > 27$
{{SOLVE}} $x^2 - 4 \leq 0$
{{SOLVE}} $|x + 5| = 1$
{{SOLVE}} $|x - 5| < 4$
```

Two costs, and the second is the larger one:
1. Four junk tokens at the head of every question in four stages — pure noise
   under the SNR model.
2. **The spin mechanism is a silent no-op on those stages.** Independently
   confirmed by the frame scan: 5.6, 6.9, 6.10 and 6.11 are 4 of only 10 stages
   in the entire curriculum with exactly **one** distinct question frame. The
   whole linear-inequality / quadratic-inequality / absolute-value family has
   zero question-language variety, which is the opposite of the stated
   "questions heavily spun, traces canonical" split.

**Evidence (measured 2026-07-29).** `scratchpad/slot_survival_scan.py` spins
with the training path's own `PHRASE_BANKS` (the same object
`datasets/synthetic.py:396` and `rl/source.py:232` construct) and greps for
surviving markers:

```
questions drawn: 7008
questions with a SURVIVING slot marker: 24 (0.34%)
distinct surviving names: 1
  {{SOLVE}} x24  stages=['5.6','6.9','6.10','6.11']
no surviving markers inside trace steps
```

Deep-sampled at 300 draws/stage the rate is **300/300 = 100.0%** on each of the
four; the 0.34% figure is only dilution across 1,119 stages.

Why no earlier audit caught it: every prior harness read
`Problem.question_template`, which legitimately still contains `{{SLOT}}`
markers, so a *surviving* marker was indistinguishable from an *unspun* one.

**Not affected.** 22 other unregistered-looking slot names turned up in a source
grep; all are either f-string brace artifacts (`\mathbb{{Z}}` renders `{Z}`,
not a slot), docstrings, or generators registered **only to the `-2` sentinel
stage** and therefore never drawn. `{{SOLVE}}` is the only one that reaches
training data. Traces are clean — zero surviving markers in any step.

**Fix.** Register `SOLVE` (and, defensively, the other bare-verb aliases) as an
alias of `SOLVE_QUERY` in `PHRASE_BANKS`, **or** change the four call sites to
`{{SOLVE_QUERY}}`. Prefer the call-site change: an alias makes the bank surface
ambiguous, and the four sites want the varied 10-entry verb list anyway.

**Gate. SHIPPED:** `tests/generators/test_no_surviving_slot_markers.py` — 1,211
tests, 1.5s. Spins every reachable generator with the training path's own
`PHRASE_BANKS` object and asserts **zero** surviving `{{NAME}}` in the question
and in every trace step. This is the check that did not exist —
`WordSpinner(strict=True)` would raise, but the training path constructs it
non-strict (`datasets/synthetic.py:396`), so nothing failed loudly.

Two details that make it a real gate rather than a formality:
- **It reads the SPUN text, not `question_template`.** Every prior harness read
  the template, which legitimately still contains `{{SLOT}}` markers — so a
  *surviving* marker was indistinguishable from an *unspun* one. That single
  confusion is why this defect survived every audit.
- **The `-2` exclusion has teeth.** `test_quarantined_generators_are_unreachable`
  asserts no substage config names a quarantined generator, so one cannot
  graduate out of quarantine while still emitting a broken slot. A tripwire also
  fails the file if the sweep ever shrinks below 1,000 generators, so it cannot
  pass vacuously.

Mutation-verified: reverting the 5.6/6.9 call sites to `{{SOLVE}}` produces
exactly 2 failures naming those stages; restoring returns 1,211 passed.

---

### D-7 — band 7 has 2 question frames per stage, the thinnest in the curriculum

**Stages:** 7.1 – 7.7 (Algebraic Strategy Bridge), all seven.

**Files:** `strategy_substitution_7_1`, `hidden_factorization_7_2`,
`symmetric_expression_7_3`, `vieta_transform_7_4`, `bounding_inequality_7_5`,
`parameter_cases_7_6`, `functional_equation_7_7`.

**Status:** **DONE 2026-08-01 (working tree, uncommitted).** Frames per stage
**2.0 → 95.1 mean**, measured at 400 draws through the real spin path:

| stage | 7.1 | 7.2 | 7.3 | 7.4 | 7.5 | 7.6 | 7.7 |
|---|---|---|---|---|---|---|---|
| before | 2 | 2 | **1** | 2 | 3 | 2 | 2 |
| after | 56 | 56 | 123 | 122 | 148 | 77 | 84 |

Built as **seven question-SPECIES builders**, not 26 per-lane ones — the lanes
collapse to 7 phrasing families, so there is one place to change each. Selection
is a single `spin_question(rng, *variants)` call reusing the stage-11 mechanism,
and it is the **last RNG event in `generate()`**, so the numbers in a problem are
bit-identical regardless of which phrasing wins. Traces provably untouched: zero
changed `_step(` lines in the diff, plus a per-draw assertion that
`WordSpinner.spin(step.content) == step.content`.

Grounding held on four independent checks: 0 exact-question collisions at 6,000
draws/stage (with 260-578 genuine question repeats, so the test has power);
every phrasing of one instance carries an identical numeral multiset;
`audit_trace_shape.py` reports 7 stages Tier-1 testable, **0 violations**; and
the leak/modal table is flat before vs after. Worst-case tokens rose ≤12, against
175 tokens of headroom at the tightest stage (7.4).

**Two pre-existing query-bank defects were found and NOT fixed — file these.**
`SOLVE_QUERY` contains `"What makes"` and `"For what value does"`, which are
ungrammatical at its own established call site (`What makes $(x-3)(x+5)=0$?`
needs a predicate the call site never supplies). That is 2 of 10 entries on
**every** `{{SOLVE_QUERY}} $eq$?` rendering across six modules. `COMPUTE_QUERY`'s
`"What does"` is broken in every position band 7 needs, so the agent
**declined** to route through `COMPUTE_QUERY` at all and said so. This is the
same class as the closed `CONVERT_QUERY` "Turn into" bug — the "do not re-raise"
ruling in D-5 covers **casing and doubled prepositions only**, not this. Filed
as **D-19**.

**One file outside the agent's ownership was edited**, flagged by it and reviewed
here: `test_stage7_strategy_bridge_generators.py` asserted `"{{" not in
question_template`, which is the direct negation of the sanctioned repair. The
replacement is strictly stronger — it spins with `strict=True` so an
*unregistered* bank raises (the D-6 failure mode), and separately forbids markers
in traces and answers.

**Recorded for reference, not changed:** band 12 ranges 3-9 frames, band 22 is a
flat 4 on all twelve stages. Both are now thin by band 7's standard.

**Severity (as found).** Robustness, not correctness — and the distinction
matters, so state it plainly: **the math varies fine.** Band 7 produces 37-40 distinct questions out
of 40 draws. What does not vary is the *sentence*. Each stage emits one or two
skeletons and nothing else:

```
7.1  Solve $(x + 6)² + 8(x + 6) − 33 = 0$.
7.1  Find all real $x$ such that $((x − 99)²)² − 20((x − 99)²) + 64 = 0$.
7.3  If $x + y = −9$ and $xy = 0$, compute $(x − y)²$.       <- ONE frame, 60 draws
7.5  Find the minimum of $x² − 2x − 9$.
```

This contradicts the project's own stated split — *"question language should be
heavily spun; this is where parsing robustness belongs"* — precisely at the band
whose job is strategy selection, where surface robustness is worth the most.

**Evidence (measured 2026-07-29).** `scratchpad/question_frame_scan.py`, which
spins with `PHRASE_BANKS` and collapses numerals/math spans to `#`:

```
mean distinct frames per stage, by band (1,108 stages, 24 draws/generator)
  band  7 : 2.0     <- worst in the curriculum
  band 22 : 4.0
  band 12 : 4.1
  median band: 8-10
  bands 71-84: ~23 (against a 24-draw ceiling, so a floor)
```

Held at 60 draws: 6 of 7 band-7 stages still produce ≤2 frames, and 7.3 produces
exactly 1.

**Fix.** Route the band-7 question templates through the existing query banks
(`SOLVE_QUERY`, `COMPUTE_QUERY`, `FIND_QUERY`) and add per-stage frame variants,
the same treatment stage 11 already received (`spin_question` + `GIVEN_IF` /
`IN_TRIANGLE_ABC`; see vlt `stage11-question-diversity`). No trace changes — the
DSL stays canonical.

**Gate.** Extend the stage-11 diversity regression test to assert a minimum
distinct-frame count per stage, and run it over bands 7, 12 and 22.

**Do not conflate with D-6.** Four of the ten single-frame stages in the
curriculum are the `{{SOLVE}}` bug and are fixed by D-6 alone. Band 7 is not one
of them — its templates are simply written flat.

---

### D-8 — 6.11 derives the WRONG interval; 5.6 puts the answer on trace line 0

**Stages:** 6.11 (`absolute_value_ineq_6k`), 5.6 (`inequality_linear_5f`), and
— found during the repair — 6.9 (`inequality_quadratic_6i`) and 6.10
(`absolute_value_eq_6j`).

**Status:** **DONE 2026-08-01 (working tree, uncommitted).**

> ### The entry UNDERSTATED itself: 5.6 also shipped a WRONG ANSWER
>
> This was filed as "both stages' answers are right; both stages' derivations
> are not." That is false for one of 5.6's four lanes. **`ineq_div_pos` answered
> its own question incorrectly on 100% of draws** — measured 2026-08-01,
> **509/509**:
>
> ```
> {{SOLVE}} $\frac{x}{2} \leq 8$   ->  answer key: x \leq 4     TRUE: x \leq 16
> ```
>
> The lane built `x/a <= a*x`, whose true bound is `a²·x`, while a *separate*
> block further down assumed the bound was always the drawn `x`. Nothing caught
> it because nothing ever solved the question independently — the generator was
> checked against itself. A quarter of stage 5.6 has been teaching false algebra
> for as long as the stage has existed.
>
> **Repair principle applied:** each lane now owns BOTH sides of its contract —
> the equation it renders and the bound it claims — in one branch. The div lane
> draws its bound as a multiple of `a` so `c = x/a` is exact. Splitting those two
> across different blocks is precisely how they drifted.

All four stages were rebuilt to a common shape: restate the problem, one
transformation per line, result, then a **boundary check** that substitutes the
bound and verifies it (`$8 + 4 = 12$`, `$|−2 − 3| = 5$, $|8 − 3| = 5$`) rather
than restating it. Also fixed: 6.11's nested `$= $-2 < x < 10$$`; 6.11's
`|x + 0|`; 6.10's `x + -3`; 6.10's three consecutive lines rendering the same
pair of roots; 6.9's `$= {answer}$` echo of the line above it. Signed-numeral
and centre rendering now live in ONE pair of helpers (`_num`/`_plus`/`_centred`)
shared by 6.10 and 6.11, because those two got it wrong in two different ways
from two copies of the same logic.

**Notation ruling applied here:** the trace uses U+2212 throughout and the
question and `.answer` stay ASCII (the grader folds dash variants). Mixing both
glyphs *inside* one derivation is the thing that must not happen — and the new
gate caught exactly that in my own first draft, where `ineq_sub`'s negative `c`
was interpolated through Python's `str()`.

Found while verifying D-6 end-to-end. Two independent, certified-correct,
100%-of-draws defects in the same family. **Both stages' answers are right; both
stages' derivations are not.** This is the exact failure mode CLAUDE.md names —
*"certification proves the answer is right, not that the trace derives it"* —
caught here by comparing the trace against the algebra rather than against the
answer.

#### D-8a — 6.11 solves the inequality with the wrong sign

**File:** `generators/algebra/absolute_value.py:396-397` and `:409-410`.

For `|x + b| < c` the code emits

```python
content=f"$-{c + b} < x < {c + b}$",              # :396-397
```

The correct bounds are `-c - b < x < c - b`. The **lower** bound `-(c+b)` happens
to equal `-c-b` and is always right; the **upper** bound `c+b` should be `c-b`
and is wrong for every `b ≠ 0`. The `>` branch at `:409-410` has the same defect
in both bounds (`-c + b` and `c + b`, should be `-c - b` and `c - b`).

```
Q  {{SOLVE}} $|x - 4| < 6$
   <|0|> $|x - 4| < 6$
   <|1|> $-6 < x + -4 < 6$
   <|2|> $-2 < x < 2$          <-- WRONG, correct is  -2 < x < 10
   <|3|> $= $-2 < x < 10$$     <-- correct answer, arrived at by magic jump
   A     $-2 < x < 10$
```

**Evidence (measured 2026-07-29, 600 draws):**

```
6.11 step-2 disagrees with correct algebra: 516/600   (the 84 clean draws are exactly b=0)
6.11 ANSWER matches correct algebra:        300/300
```

So 86% of this stage teaches an incorrect algebraic step and then jumps to the
right answer. Under the SNR model the derivation is not merely uninformative, it
is *actively contradicted* by the answer line — the only way to fit both is to
ignore the derivation.

**Also 6.11:** `content=f"$= {answer}$"` at `:415` wraps an `answer` that already
carries its own `$…$`, producing malformed nested LaTeX `$= $-2 < x < 10$$` in
**200/200** sampled traces.

#### D-8b — 5.6 renders the ANSWER as the problem restatement

**File:** `generators/algebra/inequalities.py:168`.

```python
content=f"Solve for $x$: ${sym} {x}$",
```

`x` is the **solution value**, not the problem, and `sym` is
`symbol.replace('\\','')` — which strips the LaTeX backslash. So the setup line
of every trace is a fragment consisting of a relation glyph and the answer:

```
Q  {{SOLVE}} $x - 3 < 8$
   <|0|> Solve for $x$: $< 11$      <-- 11 IS THE ANSWER; the question is gone
   <|1|> $3$ to both sides          <-- verb missing ("Add")
   <|2|> $= x < 11$
   A     x < 11
```

**Evidence (measured 2026-07-29, 200 draws):** step-0 numerals equal the answer
numerals in **200/200**. Also seen in the wild: `$leq 10$` — the stripped
backslash renders `\leq` as the bare word `leq`.

This is an answer leak into the **first** line of the scratchpad, at 100%, on a
stage whose answer tokens carry 10-15x weight. The `add`/`subtract` branches at
`:174-181` are additionally missing their verb.

**Severity note.** 5.6 and 6.11 are also two of the four D-6 stages, so all three
defects land on the same traces. 6.9 and 6.10 were checked at the same time and
are **arithmetically correct** — 6.10 renders `x + -3` instead of `x - 3` and
both duplicate their penultimate line verbatim, which is cosmetic. Do not sweep
them into this entry.

**Fix.**
- 6.11: `-c - b < x < c - b` in the `<` branch, `x < -c - b` / `x > c - b` in the
  `>` branch; render `x - |b|` rather than `x + -|b|`; strip the inner `$…$`
  before interpolating into the result line.
- 5.6: restate the **original** inequality at step 0 and stop stripping the
  backslash from the relation symbol; restore the verb on the add/subtract steps.

**Gate. SHIPPED:** `tests/generators/test_inequality_family_traces.py` — 16
tests, 0.8s, over all four stages. It independently **solves each question** and
compares against the answer AND the derivation lines, rather than trusting
`trace_final == answer`; every defect in this entry survives an answer-only
check, which is why nothing caught them. Five properties:
1. the answer is the true solution of the question (this is the one that catches
   the 5.6 div lane),
2. trace line 0 restates the problem, not the solution,
3. balanced, non-nested `$` across every emitted step,
4. no derivation line restates its predecessor after normalisation,
5. one minus glyph per trace.

Mutation-verified against `git show HEAD:` for both source files: **8 intended
failures**, one per documented defect (5.6 wrong answer, 5.6 answer-on-line-0,
6.11 wrong interval, 6.11 nested LaTeX, 6.10 duplicate lines, and the ASCII
hyphen on 6.9/6.10/6.11). Restoring returns 16 passed.

**Property 4 is why 6.9 was swept in after all.** This entry says not to sweep
6.9/6.10 in, and that was right about *arithmetic* — but a brand-new gate cannot
ship with a carve-out for two stages that fail it, because a known-defect list
that silently absorbs a fix is how debt becomes permanent. Their duplicate lines
were fixed instead of exempted.

---

### D-11 — three stages draw a value the answer depends on and never state it

**Stages:** 67.4 (lane `lp_upper_bound`, 1 of 4), 72.9 (whole stage), 78.2
(whole stage).

**Files:**
- `generators/optimization/constrained_discrete.py:503-518` (`_b_67_4`)
- `generators/verified_goal_breadth_c1.py:392-420` (`_riemann_72_9`)
- `generators/verified_goal_breadth_c3.py:658-683` (78.2 branch) with
  `_mi_instance` at `:421`

**Status:** **DONE (2026-07-30, working tree, uncommitted)** — The maintainer called the
defect off a 67.4 debug dump and authorised the repair, overriding the
file-don't-fix policy for these three. All gates below re-run green; the
learnability gate is `tests/generators/test_question_determines_answer.py` and
it is mutation-verified (reverting any of the three surfaces fails it, and
re-enabling 78.2's `given:` echo fails it *and* overflows the ceiling at 521).

| stage | repair | after |
|---|---|---|
| 67.4 | question states the primal: `max 5x+2y, x+y<=7, x<=2, x,y>=0; dual u=4,v=4` | 178 tok, 0 collisions/20k |
| 72.9 | question states `f(x)=…` via the renderer's own `_poly_txt`, so question and `rw:` cannot drift | 493 tok, 0 collisions/20k |
| 78.2 | question states the joint `P=[3/4,0;0,1/4]`; counts dropped as redundant; **`given:` no longer restates the surface** | 504 tok, 0 collisions/20k, cert 400/400 |

**78.2's mechanism is the interesting one and is now reusable.** Stating the
table in both the question and `given:` measured **521 tokens, over the 512
ceiling**. The maintainer's call (2026-07-30): rather than drop the `P_r·P_c` derivation
line, drop the *restatement* — "teach the model it is okay to simplify without
restating the given exactly." `verified_goal_breadth.generate` now honours
`data["restate_surface"]` (default **True**, so no other stage moved; asserted
by a test). 78.2 sets it False and its `given:` is just
`given: family=verified_information_78_2`. That is the general answer to the
surface-renders-twice problem this entry identified: **disclose once, in the
question.**

Two-zero-cell instance shrinking was measured and rejected: it collapses 126
tables → 18 and 5 answers → 3, losing the 1/6 and 1/4 buckets entirely.

Residual, not fixed: 67.4 certifies at **C1_ANSWER_ORACLE < C2_PROOF_LEAF**
(0/300). Verified pre-existing by reverting the surface line and re-running —
identical before the repair, `poisoned=0` either way. It belongs to the known
343-stage C1<C2 under-certification backlog, not to this entry.

---

**Severity (as found).** The answer is not a function of the question. Two draws of the
same question text carry different answers, so the target at the answer position
is non-unique and no capacity fixes it — this is the *answer* half of the
contract's determinism table, the half `audit_trace_shape.py` does not test.
Found because the maintainer read a 67.4 debug-generation dump and called it random.

| stage | drawn, never stated | exact ceiling |
|---|---|---|
| 67.4 `lp_upper_bound` | primal RHS `b`, `t`; answer is `b*u + t*v` | **6.64%** lane / 76.66% stage |
| 72.9 | **the integrand `coeffs`** — the question gives only rule/cells/interval | **5.03%**, whole stage |
| 78.2 | the 2x2 joint table — question gives only category counts `z1s2d1` | 90.0% answer / trace fully ungrounded |

**Evidence (measured 2026-07-30).** Ceilings are `E_q[max_a P(a|q)]` enumerated
over the generators' own draw spaces, not sampled — what a model that has
perfectly learned both the procedure and the draw prior can score.

Collision scan, **training mode** (`generate(_rng=...)`, no `problem_type`),
8000 draws/generator, all 1209 registered generators, bands 0-99:

```
COLLIDING GENERATORS: 3 of 1209
  72.9  collide=1038/1040 (99.8%)  worst=18 answers for one question
  67.4  collide= 433/1318 (32.9%)  worst= 4      (diluted: 3 of 4 lanes clean)
  78.2  collide=  12/  72 (16.7%)  worst= 2
```

At 20000 draws 72.9 reaches **38 distinct answers for one identical question**.
Bands 0-62 are clean on this axis (0 collisions in 4646 lanes at 4000 draws).

The live model's behaviour matches the 67.4 ceiling exactly: certified holdout
**0.680 (17/25)** at step 6788400 against a computed stage ceiling of **0.7666**.
It has learned everything learnable and is guessing the rest — its arithmetic on
its *own invented* constants is correct every time (`6*6+5*1=41`,
`6*6+4*3=48`), and the failing-token logits are near-uniform over the draw
(`0.20/0.16/0.15/0.15/0.10`), i.e. sitting on the entropy floor.

**78.2 is the dangerous one.** Only 5 answer buckets, so the disclosed counts
predict the answer 90% of the time. `gen_em` will read *healthy* while every
intermediate line is unguessable — guessable answer and ungrounded derivation at
once. Its collision rate understates it badly: the joint table is never in the
question at all, so even the draws that agree on an answer have unguessable
traces.

**How it got this way — all three are repair-induced, and two blame the token
ceiling in their own comments.**

- **67.4** — commit `0e6ec0c` replaced a single hardcoded instance
  (`"max 3x+2y; dual u=3,v=0"` → `"upper bound 12"`, a constant-answer stage)
  with six drawn parameters, and threaded four of the six into the surface.
  The repair for *constant answer* produced *ungrounded answer*.
- **72.9** — the 2026-07-25 answer-leak fix stripped `S={total}` out of the
  surface. Its comment reads *"surface now states only the true givens
  (rule/cell-count/interval)"* — but `f` **is** a given, and went with it.
- **78.2** — the 2026-07-26 trace-shape fix cut the surface to category counts,
  explicitly *"not the cell values"*, to hold 505 tokens. It pinned trace shape
  (Tier-1) and broke answer determinism — the two requirements in CLAUDE.md's
  own table, one optimized at the other's expense.

The shared mechanism: **the surface renders twice**, into the question *and* the
`given:` line, so every character costs double and ceiling pressure lands on the
question, which sheds givens. This is the concrete form of the standing tension
in `token-budget-answer-truncation` — here the ceiling ate the *question*, not
the trace.

**Fix.** State the missing given. 67.4: put `x+y<=b, x<=t` in the surface.
72.9: put the polynomial in the surface. 78.2 cannot simply restate the table
inside 505 tokens — shrink the instance (per the standing rule, shrink the
instance not the derivation) until the table fits, or move the stage to the
relaxed-budget post-stage.

**Gate.** **A question→answer collision test that actually ships.** There is
none today: `scripts/` has `audit_trace_shape.py` (keys on verb sequences with
payloads dropped — structurally blind to same-question/same-shape/different-
numerals), `audit_answer_shape.py`, `audit_trace_quality.py`,
`audit_canned_instances.py`, and no collision detector. `audit_trace_shape.py`'s
own docstring appeals to *"the collision test already used for answers, which
the repo treats as the decisive [test]"* — that test lives only in gitignored
`scratchpad/` and has never been a gate. Harness used here:
`scratchpad/collision_scan_training_mode.py` (session
`37c33e17`), which must be checked in.

**Harness warning for whoever writes that gate.** Do **not** iterate
`problem_type`. `numerical_sequential.py:1351 _generate_with_random_default`
routes explicit-`problem_type` calls to a frozen per-case instance kept for
smoke tests; only `problem_type=None` draws fresh. Scanning per-lane reports
bands 69/70 as 4-6 canned instances when training produces ~8700 distinct
questions per stage — a false positive this audit generated and had to retract.
`datasets/synthetic.py` and `shard_manager.py` never pass `problem_type`, so
`generate(_rng=...)` is the faithful call.

---

### D-12 — `audit_canned_instances.py` under-reports fixed pools by 17x

**Stages:** the detector itself; census below covers bands 2-84.

**Files:** `scripts/audit_canned_instances.py:41` (`CANNED_RATIO`),
`:46` (`--samples` default 40), `:62` (`names[0]`), `:88` (saturation test).

**Status:** **DONE 2026-08-01 (detector repaired; the census remains UNRULED).**
The "is a small pool a defect" question is still the maintainer's, not the detector's —
see the 40.11 ruling: a 15-instance pool was raised and **declined** as
acceptable for a refutation drill. What was filed here is that the *measurement*
was wrong, and that is what was fixed. **No stage has been filed off the new
census and none should be without a hand-check.**

> ### A THIRD hole, found during the repair: it counted phrasings, not instances
>
> The detector keyed on `question_template`, which is heavily spun in the
> verified-goal bands. So **79.3's 29-instance pool read clean at every sample
> size** — the detector could not see the very stage being repaired two entries
> up. Now keyed on `cert_payload`'s `surface` where one exists, falling back to
> the question otherwise so no non-verified-goal number moves.
>
> This is the same defect class as the other two: the measurement was of the
> wrong quantity. It is also the third time in this document that a
> question-keyed audit has lost power to question diversity (cf. D-16's closing
> note). **Key on the surface, not the question.**

Corrected census: old code at old defaults flagged **8 stages**; repaired and
question-keyed, **135**; repaired and instance-keyed (the shipping default),
**181 stages / 207 generators**, 51s for the full bands 2-84 sweep. Bands
59/61/62/71/72/73/77/78/81/83/84 appear *only* under instance keying. Thinnest:
83.5 (4), 61.1/61.7 (5), 77.8 (7).

**Gate. SHIPPED:** `tests/generators/test_canned_instance_detector.py`, 15 tests.
Synthesises pools of known size and asserts the verdict both ways — 20/24/30
flagged, the old 40/200 settings shown to miss them, an unbounded space not
flagged, a pool hidden behind spun phrasing flagged.

**Two things in that gate worth reading before trusting any similar fixture:**
- **`random.Random(seed).randrange(20)` over consecutive seeds is a
  low-discrepancy sequence, not an iid sample** — it covers a 20-item pool in
  ~20 draws. With the naive fixture the old-settings control test **passed for
  the wrong reason**, hiding the bug it was meant to expose. The fixture now
  burns 4 rng calls first, putting it within ~8% of the coupon-collector curve,
  and a test pins that so it cannot drift back.
- **Falsification against the literal old file was worthless** — it exposed no
  importable detector, so the test errored at collection rather than failing on
  the assertion. A shim carrying the original two-pass loop at `samples=40` was
  installed instead, giving the real `5 failed, 7 passed` with per-pool messages.

**Detection ceiling measured, not asserted:** flags pools up to ~150; **misses
200**. A 300-item lookup table still reads clean. Both ends are pinned by a test
so the docstring cannot over-claim.

**Severity.** The detector is the only thing standing between us and a stage the
model memorises in one pass. Run at its defaults it reports **8** saturated
fixed pools across bands 2-84. Run at `--samples 400` on the same code it
reports **134**. 126 stages were invisible.

**Evidence (measured 2026-07-30).** Two independent holes:

1. **The saturation test fails at exactly the pool sizes it hunts.**
   `saturated = seen_large <= seen_small * 1.10` compares distinct counts at
   `samples` (40) vs `samples*5` (200) draws. A 20-item pool needs ~72 draws to
   be fully seen (coupon-collector, `20·H₂₀ ≈ 72`), so 40 draws finds ~18 and
   200 finds 20 — and `20 > 18×1.10 = 19.8` reads as *"still growing → clean."*
   Verified case by case:

   ```
   15.10 restricted_permutations   small=18 large=20  saturated=False -> clean
   15.11 derangements              small=18 large=20  saturated=False -> clean
    9.4  right_triangle_altitude   small=24 large=27  saturated=False -> clean
   26.4  descent_structural_induc  small=18 large=20  saturated=False -> clean
   84.3  verified_goal_84_3        small=19 large=24  saturated=False -> clean
   10.11 trig_radian_triangle      small=22 large=28  saturated=False -> clean
    9.8  heron_exact_area          small=21 large=22  saturated=True  -> FLAG
   18.7  case_proof_skeleton       small=19 large=20  saturated=True  -> FLAG
   ```

   The docstring's reasoning for preferring saturation over a raw ratio is
   *correct*; the sample sizes chosen to implement it are both too small.

2. **Only `names[0]` is examined.** Stages with several generators hide canned
   siblings behind a rich first entry. `for_stage("6.10.5")` returns
   `['exp_eq_log', 'exp_equation_diversity_a_6_10_5',
   'exp_equation_diversity_b_6_10_5']` — index 0 is rich, indices 1 and 2 have
   **8 distinct questions each**. Same shape at 6.11.2, 6.12.1, 6.12.2, 6.12.3.
   So even the corrected 134 is a stage-level undercount.

**Per-generator census (training mode, 8000 draws, 1209 generators):**

| distinct questions | generators |
|---|---|
| ≤10 | 12 |
| 11-30 | 22 |
| 31-100 | 140 |
| 101-300 | 136 |
| 301-1000 | 189 |
| >1000 | 710 |

Thinnest: 6.9 `inequality_quadratic_6i` (**6**), then 6.10.5 ×2, 6.10.6 ×2,
6.12.1 ×2, 6.12.2 ×2, 6.12.3 ×2 and 20.7 at **8** each, 11.14 (14), 18.10 (16),
18.16 (16), 6.11.2 ×2 (17). CSV:
`scratchpad/census_training.csv` (session `37c33e17`).

Almost all of these sit **far behind the frontier** (bands 6, 9, 10, 11, 15, 18,
20, 24, 26 — the run is at 67.4), so they are consumed debt, not a clock. 84.3
and the band-71/77/78/81/82/83/84 entries in the corrected list are ahead of it.

**Fix.** Raise the default `--samples` to at least 400 and iterate every
generator per stage rather than `names[0]`. Then hand-rule the census: per the
40.11 precedent, pool size alone is not a verdict.

**Gate.** A self-test for the detector, in the shape of
`tests/generators/test_trace_shape_determinism.py`: synthesise a generator with
a KNOWN pool of exactly N instances and assert the detector flags it, for N
around the sample size where it currently fails (N=20, N=30). A detector nobody
has seen fail is not evidence of anything.

---

### D-13 — 16.11 / 23.1 / 16.3 run ~2.6x over the 512 ceiling and lose their answers

**Stages:** 16.11, 23.1, 16.3. (75.2 was the fourth and is **repaired**, below.)
**Plus two found 2026-08-01 by the D-9 corpus re-scan, in the FOUNDATIONS:**
**3.13** (`fraction_multistep`, 21/200 over, max **637**) and **4.10.5**
(`decimal_pemdas_3op_full`, 7/200 over, max **535**). Neither has ever been on an
over-budget list; both were invisible to earlier scans because those measured at
`difficulty=0.5` while training generates at 1.0 (see the method ruling in D-9).
3.13 has prior truncation history — vlt `stage-3-13-3-truncation-fix` — so this
is a recurrence, not a first offence. The D-9 length gate now resamples these
rather than clipping them, so they are no longer *lossy*; they are still
oversized and still want instance surgery.

**Files:** recorded in `tests/generators/test_token_budget_repair.py`
`FROZEN_OVER_BUDGET`.

**Status:** **DONE 2026-08-01 (working tree, uncommitted).** Verified in the main
tree at difficulty 1.0, 400 draws: **16.3 max 440, 16.11 max 444, 23.1 max 444,
0/400 over 512 on all three.** `FROZEN_OVER_BUDGET` is now **empty**.

**Root cause (worth knowing before touching this family).**
`advanced_strategy.py::_power_ladder` renders *every* rung `base¹..base^e` at
~12 tokens each, so moduli 100/101 produce ~1,200 tokens of `eval:` alone. The
counter-intuitive part: **a reduced exponent of 0 renders the FULL period, not
an empty ladder**, so `exponent=100, φ=100` is the most expensive draw rather
than the cheapest.

**Lever order, per D-14 — and the first lever was genuinely unavailable.**
`given:` does restate the question, but
`certification/oracles/number_theory.py::_euler_fermat_wilson_checks` **parses
`given:` to recover `(base, exponent, modulus)` for its independent recompute**.
Dropping the restatement downgrades the whole family to `unknown`. That is now
recorded in a code comment so nobody re-tries it. So: instance surgery, via one
constant `MAX_LADDER_RUNGS = 32` applied as a **candidate-pool filter before the
rng picks**, in 5 lanes. **No derivation line was removed** and surviving draws
render byte-identically. The bound is not perched on a cliff — no lane's
realised ladder falls between 25 and 33.

**Answer-space impact (8,000 draws), the check D-14's precedent demands:**
16.3 41 → 39 distinct (entropy 4.321 → **4.354** bits); 16.11/23.1 44 → 40
(3.955 → 3.900 bits, modal share **unchanged**). Nothing like the 5→3 collapse
D-14 rejected. The 6 lost answers all needed 99-rung ladders.

**A leak the repair introduced, then removed — this is the transferable bit.**
The cap alone raised 16.11's answer-copies-a-question-literal rate **8.56% →
12.78%**, because it preferentially deleted the *expensive, non-copy* instances
and left the cheap ones, whose answer is `base¹ = base`. **An instance filter
selected on cost is not neutral with respect to answer quality.** Fixed by also
filtering the prime pool to primes retaining an exponent that does real work.
Final 9.16% stage-level vs 8.56% baseline; 16.3 improved to 8.04%.

Certification held at **400/400 C2_proof_leaf, 0 rejected**, before and after.

**Residual, accepted and flagged rather than hidden:** 16.11 sits +0.6pp above
its baseline copy rate, from `euler_valid` survivors of the form `a^(kφ+1) ≡ a`
— CLAUDE.md's *deliberate* claim-echo class. Shrinking further would cost real
answers.

**Severity.** Truncation is **right-side**, so everything past 512 eats the tail
of `<|A|>…<|/A|>` and its EOS. These stages do not merely run long — a fraction
of their samples teach a trace with no answer on it, at 10-15x answer weighting.

**Evidence (measured 2026-07-30, 1000 draws each, real spin + format path):**

| stage | worst tokens | draws whose answer block is truncated |
|---|---|---|
| 16.11 | 1361 | **75 / 1000** |
| 23.1 | 1361 | **75 / 1000** |
| 16.3 | 1331 | **19 / 1000** |

`FROZEN_OVER_BUDGET` already carried 16.11 and 23.1 at **1238** — that figure
came from a smaller sample and is now corrected. **16.3 was never listed at
all**; it was found by a curriculum-wide sweep, which is the only reason we know
about it. All three are behind the 32.5 rollback target, so they are frozen
debt rather than an oversight — but the recorded numbers understated them and
the list was incomplete.

**Fix.** Not attempted. At 2.6x the ceiling these need real instance surgery,
not the two cheap levers 75.2 responded to. Re-measure before starting.

**Gate.** Already exists and now covers them: `test_token_budget_repair.py`
asserts every listed stage is ≤512 and records these three as known-over.
**Its `DRAWS` was raised 60 → 400 in the same pass** — a rare-instance overflow
is still an overflow, and 60 draws had only a 21% chance of catching 75.2's
0.4% tail versus 80% at 400. That power gap is why 75.2 sat over the ceiling
un-flagged. Whole file costs ~7s at 400.

---

### D-14 — 75.2 exceeded the ceiling on 0.4% of draws — REPAIRED

**Stages:** 75.2. **Files:** `generators/verified_goal_breadth_c2.py:551`.

**Status:** **DONE (2026-07-30, working tree)** — 561 → **496** tokens, 0 over
ceiling at 4000 draws, certification 400/400 C2_PROOF_LEAF.

**Evidence.** The subset construction emits one `eval:` line per reachable
subset, and multi-element subsets cost up to 64 tokens each. Measured over 4000
draws, the maximal instance — all 2³ subsets including ∅ — was the **only** one
that did not fit:

```
subsets=1  2.6%  max 242      subsets=5   9.6%  max 432
subsets=2 29.5%  max 307      subsets=6   5.6%  max 473
subsets=3 26.2%  max 364      subsets=7   1.8%  max 492
subsets=4 24.3%  max 417      subsets=8   0.4%  max 516  <- the only overflow
```

**Fix, in the order the standing rules prefer.** First the free lever: the NFA
transition table costs **58 tokens** and rendered twice, so `restate_surface`
(D-11's mechanism) dropped the `given:` echo — 561 → 516, data still fully
disclosed in the question. That alone was not enough. Then instance surgery:
reject the 8-subset draw — 516 → 496. **No derivation line was removed**, and
the answer space keeps 7 of its 8 values with the distribution intact.

That ordering generalises: **when a stage is over budget, look for a
restatement before you look for a derivation line to cut.**

---

### D-17 — 22 quarantined generators emit unregistered `{{SLOT}}` names

**Stages:** none — all 22 are on the `-2` quarantine sentinel.
**Files:** `generators/algebra/{complex,exponents,logarithms,roots,sequences,series}.py`,
`generators/geometry/extended_geometry.py`.
**Status:** QUEUED — **dead code, deliberately not fixed 2026-08-01.**

**Severity: zero today, and that is the entire point of filing it.** Found by
the D-6 gate sweep. 20 distinct unregistered names across ~40 call sites:
`{{COMPUTE}}`, `{{SIMPLIFY}}`, `{{EVALUATE}}`, `{{TRANSFORM}}`, `{{FIND_TERM}}`,
`{{FIND_SUM}}`, `{{FIND_AREA}}`, `{{FIND_VOLUME}}`, `{{FIND_SA}}`,
`{{FIND_ARC}}`, `{{FIND_SECTOR}}`, `{{FIND_CENTER}}`, `{{FIND_DISTANCE}}`,
`{{FIND_EQUATION}}`, `{{FIND_CIRCUMFERENCE}}`, `{{COMPUTE_LOG}}`,
`{{COMPUTE_POWER}}`, `{{COMPUTE_ROOT}}`, `{{VERIFY_QUERY}}`, and
**`{{COMPUTER_LOG}}` — a typo of `{{COMPUTE_LOG}}`, which is itself
unregistered**, so the typo was invisible twice over.

**Verified unreachable** (2026-08-01): 64 generators sit on stage `-2`, and
**none is named by any entry in `SUBSTAGE_CONFIGS`**. So they never reach
training data. This closes out the 2026-07-29 note that "22 other
unregistered-looking slot names turned up in a source grep" — that was a grep,
this is a measurement, and it agrees.

**Why not fixed.** A mechanical remap to a registered bank produces
ungrammatical questions on most of these sites, because the slot sits in front
of a clause that already carries its own verb:
`{{TRANSFORM}} Reflect $(x,y)$ across the $x$-axis.` → *"Find Reflect (x,y)…"*.
Doing it properly means rewriting ~40 question templates in code nothing trains
on. Not a good trade while live entries are open.

**Gate.** ~~Already covered — `test_quarantined_generators_are_unreachable`~~
**THAT GATE WAS VACUOUS. See below.**

---

**RESOLVED 2026-08-01 (working tree, uncommitted) — for 4 of the 7 files.**

Decided per generator on a live-coverage sweep (every registered generator with
`stage != -2`, sampled, plus `configs/atoms/*.yaml`), not by reflex.
**9 deleted, 8 repaired.** Roster 64 → 55.

**DELETED — superseded by a live generator, so repairing templates nothing
trains on was the wrong trade:**

| deleted | superseded by |
|---|---|
| `sequence_arithmetic_10h` | `arith_seq` **6.15.1** — in the SAME FILE |
| `sequence_geometric_10i` | `geom_seq` **6.15.3** — same file |
| `series_arithmetic_10k` | `arith_series` **6.15.2** — same file |
| `series_geometric_10l` | `geom_series` **6.15.4** (+ `rounded_closure_52_6_1` for the infinite case) |
| `circle_area_circumference_9f` | `formula_sub_pi` 5.9.3 (`A=πr²`, `C=2πr`) |
| `circle_arc_sector_9g` | `arc_length_radians_63_3`/`sector_area_radians_63_4` + 10.10/10.13 (radians, broader) |
| `line_equations_9k` | `slope_from_points` 5.10.1‑5.10.4 + `coordinate_line_intersection_11_4` — a strict superset |
| `geo_transformation_9l` | `reflection_rotation_11_6` (superset) + `vector_matrix_geometry_bridge_11_19` |
| `circle_equation_9m` | `coordinate_set_notation_bridge_11_17` `locus_circle` |

**REPAIRED — the slot now points at a registered bank, because the content is a
genuine corpus gap:**

| kept | why no live generator covers it |
|---|---|
| `complex_basic_10n`, `complex_multiply_10o`, `complex_divide_10p` | isolated `(a+bi)` add/sub, general FOIL and conjugate division exist NOWHERE live; 11.18 only does ×i/×(−i) and modulus/conjugate, and 73.1/73.4/73.7 only fuse them inside an expression tree with no earlier on-ramp |
| `sequence_fibonacci_10j` | no live generator teaches a two-seed recurrence as a sequence; `rounded_closure_55_5` runs the same recursion as band-55 stair-counting DP |
| `series_sigma_10m` | **zero** live generators ask the model to evaluate `\sum_{i=1}^{n}`; 36.11 uses `Σ` only as internal trace shorthand |
| `volume_3d_9h` | cone volume — the only live cone (`sphere_cone_calculus_geometry_64_11`) is the `degenerate_cone` `h=0` case, which returns 0 without exercising the formula |
| `surface_area_9i` | **no live generator carries any surface-area formula**; `formula_substitution.py` has volume/area/perimeter only |
| `distance_point_line_9j` | point-to-**line** distance is absent from every generator AND every atom in `configs/atoms/` (point-to-point and midpoint are covered, which is a different formula) |

Remaps used, all sentence-initial so the banks' capitalisation is correct:
`{{COMPUTE}}`→`{{COMPUTE_QUERY}}`, `{{EVALUATE}}`→`{{COMPUTE_QUERY}}`,
`{{FIND_TERM}}`→`{{FIND_QUERY}}`, and
`{{FIND_VOLUME}}`/`{{FIND_SA}}`/`{{FIND_DISTANCE}}`→`{{GEOMETRY_FIND_QUERY}}`
with the clause rewritten to start lowercase ("… the volume of a sphere with
radius 3.") so all 8 bank entries read grammatically. Fibonacci additionally now
STATES its seeds (`F_1=1, F_2=1, F_k=F_{k−1}+F_{k−2}`) — previously the question
was ungrounded on the convention.

These are **slot-clean, not graduation-ready**: they predate the canonical trace
DSL and have no certification oracle. `_rng` reproducibility (D-18) was fixed in
the six of them that drew their lane from the global module.

### The gate was VACUOUS — and the obvious rewrite is too

`test_quarantined_generators_are_unreachable` read
`getattr(config, "generators", None) or getattr(config, "generator_names", None)
or []` off each `SubStageConfig`. **That dataclass has neither attribute**
(`stage_id`, `parent_stage`, `name`, `description`, `vocab_tier`,
`allowed_domains`, `min_steps`, `max_steps`, …). The loop saw `[]` for all 1,103
substages, `wired` was always `{}`, and the assertion could not fire under any
mutation. It also watched the wrong mechanism: substage configs do not name
generators — `GeneratorRegistry.for_stage()` resolves them out of `_by_stage`,
populated at registration from each generator's own `stage` property.

**The trap:** the natural rewrite ("is any quarantined generator reachable?") is
*also* structurally incapable of failing, because the moment `stage` stops being
`-2` the generator leaves the quarantined set — the defining predicate is the
flagging predicate. Verified by mutation: graduating `volume_3d_9h` to 9.6
passes both.

Replaced with three tests: a **pinned 55-name roster** (mutation-verified: the
graduation fires it), an index-vs-property agreement check, and an
exclusion-completeness check that no third category escapes the sweep.

**STILL QUEUED — `algebra/{exponents,logarithms,roots}.py`** (7 generators,
~19 call sites, including the `{{COMPUTER_LOG}}` typo at `logarithms.py:933`).
Same sweep says all 7 are superseded by live band 6.9/6.10/6.11
(`alg_exp_prod_quot` 6.9.1, `alg_exp_power_zero_neg` 6.9.2, `alg_exp_lg` 6.9.4,
`alg_log_basic` 6.10.1, `alg_log_properties` 6.10.2, `alg_radical_simplify`
6.11.2, `alg_rationalize` 6.11.4, plus the `*_diversity_*` siblings) —
**recommend DELETE all 7**, which removes the typo site outright. Only
`logarithm_natural_10g`'s direct `\ln e^k` / `\log_{10}` evaluation is a
judgement call, and it is a base substitution into `alg_log_basic`'s formula.
Deleting requires editing the roster literal in
`test_no_surviving_slot_markers.py` and the re-exports in `algebra/__init__.py`.

---

### D-18 — `generate(_rng=...)` was NOT reproducible: the lane came from the global RNG

**Stages:** 5.6, 6.9, 6.10, 6.11 (live) — **FIXED 2026-08-01**. Plus 22
quarantined generators, still unfixed (see D-17).

**Files:** `generators/algebra/inequalities.py`,
`generators/algebra/absolute_value.py`.

**Status:** **DONE for every live stage; QUEUED for the quarantined 22.**

**Severity.** The whole repo — every audit, every harness in this document, the
shard writer — draws with `generate(_rng=random.Random(seed))` and treats that
as a reproducible sample. On these generators it was only *partly* seeded:

```python
if problem_type is None:
    problem_type = random.choice(self.problem_types)   # GLOBAL module rng
rng = kwargs.get("_rng", random)                       # ...resolved AFTER
```

The lane was drawn from the global `random` module and everything after it from
`_rng`. So the same seed produced a **different lane on every run**:

```
trial 0  ['ineq_add', 'ineq_sub', 'ineq_div_pos', 'ineq_mul_pos', ...]
trial 1  ['ineq_mul_pos', 'ineq_mul_pos', 'ineq_add', 'ineq_add',  ...]
trial 2  ['ineq_sub', 'ineq_add', 'ineq_add', 'ineq_add',          ...]
```

Consequences: a shard is not reproducible from its seed, and **any seeded audit
of these stages is flaky in its lane mix** — which is exactly how this was
found, as an intermittent failure while building the D-10 ledger.

**Fix.** Resolve `rng` first, then draw the lane from it. All four live stages
verified reproducible over 3 runs x 20 seeds.

**The static scan badly understated it — the real extent is a DYNAMIC measure.**
A source regex found 26 generators picking `problem_type` from the global
module, only 4 of them live. But the decisive test is behavioural: draw 5 seeded
samples, perturb the global RNG, draw them again, and compare.

```
live generators (excluding the -2 quarantine) : 1209
NOT reproducible for a fixed _rng seed        :   48    <- before
                                              :   13    <- after this pass
  by band, before: 0:1  1:1  2:12  3:14  4:5  5:5  6:10
```

**Every one is in the arithmetic/algebra foundations, bands 0-6** — the operand
draws for addition, subtraction, multiplication, division, fractions, decimals,
PEMDAS, quadratics and systems. `_rng` was accepted into `**kwargs` and then
never read; the operands came from the global module. **So the foundational
curriculum's sample stream was never reproducible from a shard seed**, and no
audit of those bands can be replayed exactly.

**Fix applied:** bind `rng = kwargs.get("_rng", random)` at the top of each
`generate()` and draw through it — 35 methods, ~150 call sites, across
`arithmetic/{addition,subtraction,multiplication,division,substage_basic}.py`,
`fractions/{operations,simplify,convert}.py`,
`algebra/{quadratic,polynomials,systems,evaluation}.py`,
`formatting/format_only.py`.

**One site deserves naming.** `multiplication.py` and `division.py` contained

```python
# Create RNG for consistent symbol choice within this problem
rng = random.Random()          # <- fresh, UNSEEDED, shadowing the caller's rng
```

The comment describes a real intent (one RNG per problem so the symbol spin is
self-consistent) and the implementation defeats seeding entirely. Removed; the
caller's rng serves the same purpose.

**13 remain, and they are the harder half:** `decimal_arithmetic`,
`negative_mixed_2v/2.29.2/2.30.2/2.30.3`, `pemdas_negative_2w/2z/2za`,
`polynomial_expansion`, `polynomial_factoring`, `quadratic_equation`,
`quadratic_formula`, `systems_of_equations`. These reach the global RNG from
**helpers outside `generate()`**, so the per-method rebind does not reach them
and each needs threading by hand. Not attempted.

**Also found, pre-existing and NOT caused by this pass** (verified against
`git show HEAD:`): `order_of_operations.generate()` does not accept `_rng` at
all — it raises `TypeError`. Every seeded harness in this document has been
silently skipping that generator.

**Harness rule until the remaining 13 are done:** call `random.seed(seed)` in
addition to passing `_rng`. The D-10 ledger flaked until its probe did.

**Gate.** Still to write: "every live generator produces identical output for a
fixed seed across two runs with the global RNG perturbed between them," with the
13 above as a frozen shrinking list. The sweep above is the implementation — it
runs over all 1209 in a few seconds.

---

### D-19 — two `SOLVE_QUERY` entries are ungrammatical at their own call site

**Stages:** every stage using `{{SOLVE_QUERY}} $eq$?` — `algebra/linear.py`,
`algebra/absolute_value.py` (6.10, as of 2026-08-01), `algebra/algebra_advanced.py`,
`number_theory/modular.py`, `number_theory/diophantine.py`,
`algebra/strategy_bridge.py` (band 7).
**Files:** `language/banks/queries.py`.
**Status:** QUEUED — found 2026-08-01 during D-7, deliberately not fixed there
(the agent's remit was additive-only on that file).

**Severity.** 2 of `SOLVE_QUERY`'s 10 entries need a predicate the call site
never supplies, so ~20% of renderings on every one of those stages are
ungrammatical:

```
What makes $(x - 3)(x + 5) = 0$?
For what value does $(x - 3)(x + 5) = 0$?
```

`COMPUTE_QUERY`'s `"What does"` has the same shape and is broken in every
position band 7 needed, which is why D-7 **declined to route through
`COMPUTE_QUERY` at all** — a bank entry defect is currently costing us question
diversity elsewhere.

**This is NOT covered by the D-5 ruling.** That ruling closed the query-bank
issue for **casing** and **doubled prepositions** specifically, and its evidence
was a scan for those two things. Entries that are ungrammatical because they
require a *complement* are a third failure mode and were never scanned for.

**Fix.** Either split the bank into complement-taking and complement-free lists
with the call sites choosing, or supply the missing predicate at the call site
(`{{SOLVE_QUERY}} $eq$ true?` reads correctly for both). Prefer the former —
the two-part pattern already exists as `SLOPE_INTERCEPT_QUERY` +
`SLOPE_INTERCEPT_TARGET`.

**Gate.** The static sweep in D-5 checked casing and prepositions. Extend it to
render every bank entry at every call site and assert the result parses as a
grammatical question — or, cheaply and more honestly, assert that no bank mixes
complement-taking and complement-free entries.

---

# Rulings — do not re-raise

Recorded so future audits stop re-flagging settled questions.

### A stage whose complete space is small is not a canned pool (2026-08-01)

`scripts/audit_canned_instances.py` flags a generator when its distinct-question
count saturates AND sits under 25% of the draws — a threshold calibrated for
generators that *replay a fixed list* rather than generate. It cannot tell that
apart from a generator whose space is genuinely finite and fully enumerated.

**Three stages are permanently flagged and are correct as they stand:**

| stage | space | why it is a ceiling, not a pool |
|---|---|---|
| 84.3 | 36 | S₃ × S₃, every pair reachable. S₄ measured at +82 tokens against 512 — see the residuals note above. |
| 84.2 | 44 | 9 theorems × their full hypothesis subset lattices. Every subset reachable (gated). |
| 83.8 | 119 | Every (support scale, probability) pair that prints inside the token ceiling. Calibrated by forcing all 149 candidates through the tokenizer. |

**Before filing one of these, check which kind you have.** The distinguishing
question is not the count — it is *whether a draw outside the pool exists and
was excluded on purpose*. A canned pool has instances it could generate and
does not; these three do not. The evidence to attach is the enumeration and
the measurement that bounds it, both of which live in the builder comments.

What WOULD be a real finding here: a bound that is stale (the ceiling moved,
e.g. because an echo was dropped and nobody re-calibrated), or a bound that was
never measured and is just a hand-written grid. Both were true of 83.8 and 84.2
until 2026-08-01. Re-derive the bound; do not re-file the flag.

### Naming the technique in the question is CORRECT (the maintainer, 2026-07-29)

The word `homomorphism` appearing in a question whose answer is
`homomorphism;…` is **not** a leak — it is teaching association. Per the
pretraining contract: *the question fixes the procedure; the computation
produces the values.* A stage that states its method is fine; a stage that
states its result is broken. Do not file "the answer word appears in the
question" as a defect.

### `max_digits` stays accepted-and-ignored — D-10 WILL NOT FIX (the maintainer, 2026-08-01)

Ruling: *"don't do d-10 at all."* Neither honour the keyword nor delete it from
the signatures. 344 of 348 `(stage, generator)` pairs that set `max_digits`
ignore it entirely, and that is now the documented steady state.

**Why this is safe to leave, and would not have been six hours earlier:** the
trap was that setting `max_digits: 6` on a stage config reads as a successful
number-space widening, produces byte-identical training data, and fails
silently — no error, no warning, no test. `tests/generators/test_max_digits_is_
honoured.py` now carries a **two-way ledger** of the 344 inert pairs: adding a
new inert config fails, and repairing one without shrinking the list also
fails. The parameter is still inert; it is no longer *quiet*. The harm was the
silence, and the silence is fixed.

Do not re-file this as "an accepted-and-discarded parameter is worse than an
absent one" (which is true, and was the original argument). The cost of acting
on it is edits to ~90 generator classes plus `base.py`, and for many of those
the parameter is not merely ignored but **meaningless** — `10.1
inscribed_angle_10_1` yields 358 because that is a degree measure, not an
operand width, and a one-digit inscribed angle is nonsense. Real number-space
work needs a shared draw utility, not this keyword.

### 40.11 is fine apart from the multiset (the maintainer, 2026-07-29)

Raised and declined in the same session:

- **15-instance pool.** `_draw_composite_n` yields 15 moduli, so the stage has
  15 distinct traces and 4 answers. Declined — acceptable for a refutation drill.
- **`goal: refute or certify` / `route: refute` constant.** The lane never
  certifies. Declined.
- **`not_field:` prefix constant across the lane.** Declined — constant-label,
  the deliberate category in the answer-signal taxonomy.
- **40.11 duplicates 39.6's not-field branch.** Declined.

### Already settled in CLAUDE.md — do not re-litigate

- **Band 57 is RETIRED** (maintainer 2026-07-19). Its 7 ceremony stages are dead
  code, not work items.
- **Step tokens `<|0|>`–`<|9|>` wrap after 9** by design
  (`core/formatter.py:24`). A >10-line trace legitimately repeats `<|0|>`.
- **26.1 leak flag is a FALSE POSITIVE** — the answer is `min(S)` over a set the
  question enumerates; it is a substring while still requiring real work.
- **9.2 is a deliberate claim-echo** — the answer equals the given because the
  theorem is an equality.

---

# Repaired, not queued (provenance)

### 2026-07-29 — multiset rendered as a set, bands 38/39/40

`_set` sorted but did not deduplicate, and three call sites fed it raw
multisets: the image of `j ↦ k·j mod n` repeats every element `gcd(k,n)` times.
Z_49 printed 49 entries for a 7-element image; Z_55 printed 55 for 11. Wrong
notation under `∈`/`∌`, and 37% of the sampled 40.11 instance was repeated
digits (310 → 196 tokens after the fix).

Fixed at the helper in all three copies —
`generators/abstract_algebra/groups.py:46`, `rings.py:37`,
`certification/oracles/abstract_algebra.py:75` (that last one is a **deliberate
independent recompute**; it must stay a separate function and stay
byte-identical, so it was changed in lockstep rather than merged).

Affected 7 stages: 40.11 (all draws), 39.6 (137/200), 38.2–38.6 (the
`row 1: T[1][·]={1,1,2,3}` no-inverse lane, which I initially missed by reading
instead of measuring).

Verified: 9,200-sample before/after diff over all 46 generators in 38/39/40 —
answers, question templates and cert payloads byte-identical, traces changed at
exactly those 7 stages. 23,000-sample runtime audit — exactly 3 call sites ever
receive a multiset, all 3 feeding membership claims (`∌1`, `0∉ row x`); no
cardinality claim affected. Gate:
`tests/generators/test_set_notation_dedupes.py`, falsified by reverting
`rings.py` on disk (4 of 7 tests fail). Full suite 3,582 passed / 3 failed
(the D-4 vocab tests, pre-existing).

### D-9 — 13 stages lose their answer block to 512-truncation in ~every draw

**Stages (100% of draws unless noted):** 24.14, 25.3, 34.16, 34.17, 34.18, 58.5,
60.5, 62.3, 62.7, 78.9, 80.8 (37/40), 83.8, 84.3.
**Also ≥50%:** 78.2, 72.10, 30.8 (75%), 84.9, 25.15 (62.5%), plus 20 stages
overflowing ≥50% and 40 stages overflowing at all.

**Files:** the tokenize/pad path, not a generator —
`datasets/shard_manager.py`, `datasets/synthetic.py`.

**Status:** **DONE 2026-08-01 (working tree, uncommitted)** — reject-and-resample
gate shipped, and the corpus re-measured. See the resolution at the end of this
entry. **The 13 stages named below no longer overflow at all; the overflow has
MOVED to four foundations stages nobody had flagged.**

> ### METHOD RULING 2026-08-01 — measure at difficulty 1.0, and it is not optional
>
> `core/constants.py::normalize_generation_difficulty()` **ignores its argument
> and returns `DEFAULT_GENERATION_DIFFICULTY` = 1.0**, and the shard path calls
> it on every draw. So training only ever generates at 1.0.
>
> A harness that calls `generate(...)` directly gets the *signature default of
> 0.5* instead, and band generators scale their instance ranges with difficulty
> — so a 0.5 measurement understates real trace lengths. **My own first re-scan
> made exactly this error** and reported 3.13 and 4.10.5 as clean at 0/200; at
> 1.0 they are 21/200 and 7/200 over the ceiling. Every length or instance-size
> figure in this document taken with a direct `generate()` call and no explicit
> difficulty is suspect for the same reason.

**Severity.** This is the failure mode the token-budget note predicted, now
observed. `_tokenize` does **not** truncate; the cut happens at shard assembly:

```python
actual_max_len = max(len(s["input_ids"]) for s in tokenized_samples)
actual_max_len = min(actual_max_len, max_seq_len)      # :1046  -> right-side cut
```

There is **no length reject-gate** on this path. The certification quarantine at
`:933` catches certification failures only, so an overlong sample is silently
clipped rather than resampled. Because the cut is right-side and `<|A|>` sits at
the end, the stages above are training on a trace whose **answer block is
amputated** — the model never sees `<|/A|>`, and the answer itself is partial or
absent. Answer tokens carry 10-15x weight, so the weighting is landing on
whatever fragment survived.

**Evidence (measured 2026-07-29).** Real StarCoder2 tokenizer, formatted through
`ProblemFormatter.format(WordSpinner.spin_problem(...))`. Corpus-wide over 4,672
samples from 1,108 stages:

```
p50=217   p90=400   p99=545   max=684
over 512: 94 (2.01%)      over 400: 466 (9.97%)
stages with ANY draw over 512:   40 of 1108
stages overflowing >=50% of draws: 20
draws losing the closing <|/A|>:  179
```

Re-verified on the 13 worst using the shard path's own call
(`generate(difficulty=1, max_digits=cfg.max_digits, min_digits=cfg.min_digits, _rng=…)`),
40 draws each — `max_digits` is `None` for all 13, so no instance-shrinking
applies:

```
  84.3   over512=40/40  answer_lost=40  p50=559
  62.7   over512=40/40  answer_lost=40  p50=594
  60.5   over512=40/40  answer_lost=40  p50=593
  80.8   over512=37/40  answer_lost=37  p50=544
  24.14  over512=40/40  answer_lost=40  p50=526     (all 13 listed in the scan)
```

**25.3 and 25.15 are on this list and were supposedly repaired.** The proof-band
trace redesign rebuilt 25.1/25.3/25.12/25.15/30.11/30.12 specifically because
they truncated past 512. 25.3 measures 40/40 over and 25.15 measures 62.5% over
today. Either the repair regressed or it was verified by a different length
measure than the tokenizer. **Re-measure before assuming either.**

**Bands with negative headroom at p95** (512 − p95): 62 (−89), 60 (−79), 84
(−74), 83 (−67), 78 (−55), 34 (−43), 25 (−41), 80 (−39), 72 (−38), 58 (−31),
73 (−17), 24 (−14).

**Fix.** Two parts, and the first is not optional:
1. **A reject-and-resample gate at shard generation** — if a formatted sample
   exceeds `max_seq_len`, resample rather than clip, and count rejections into
   telemetry so a stage that cannot fit becomes visible instead of silently
   lossy. `Ledger.fits()` already exists as the cheap pre-flight for the
   engine-backed generators; this is the authoritative version.
2. Per-stage instance shrinking on the 13, per the standing rule *"shrink the
   instance, not the derivation."*

**Gate. SHIPPED:** `tests/datasets/test_sample_length_gate.py` — 15 tests over
both shard paths, parametrised on `require_certification`. Verified in the main
tree after merge: `pytest tests/datasets/ -q` → **60 passed**. Mutation-verified
by reverting `shard_manager.py` to HEAD while keeping the new `ShardConfig`
fields so the tests still construct (a plain revert only yields a collection
`ImportError`, which proves nothing behavioural) → **9 failed, 6 passed**, with
the decisive message `row 0 is exactly max_seq_len -- that is the right-side
CLIP of the overlong draw, not a resample`.

#### RESOLUTION 2026-08-01

**Mechanism.** `_tokenize` no longer truncates. One length rule lives in
`synthetic.py` (`check_token_length` / `LengthVerdict` / `clip_tokenized_sample`
/ `LengthGateTelemetry` / `SampleTooLongError`) and `shard_manager.py` imports
it — `Ledger.fits()` stays the cheap char/line pre-flight and its docstring
already deferred to "the shard layer's tokenizer count", so this is the
authoritative version it was deferring to rather than a second copy. Both the
certified per-sample path and the batched non-certified path now resample
overlong draws in bounded rounds; **a round that rescues zero samples ends the
loop**, so a structurally unfittable stage costs one extra round rather than the
full retry budget.

**Certification and length budgets are separate counters** — conflating them
into one `max()` broke
`test_certified_shard_manager.py::test_certified_shard_raises_on_certification_failure_without_tokenizing_or_error_sample`
(`assert 4 == 2` on retry count). Worth knowing before touching that path again.

**Exhaustion is loud, not silent:** counted per stage, logged at ERROR naming
the stage and token length, and surfaced through `get_summary()["length_gate"]`
into `curriculum_sampler.py`. On exhaustion the default policy is still `clip`
(`length_gate_policy="clip"|"error"`, `max_length_attempts=4`) — deliberately,
because defaulting to `error` would hard-crash a live run the first time it
reaches an overlong stage. **That default is a judgement call and is the maintainer's to
overrule.**

**Resume safety measured:** a shard with no overlong draw is byte-identical to
pre-gate output; only stages that actually overflow see different data.

**Re-measured corpus** (1088 stages x 64 draws = 69,632 samples, difficulty 1.0,
real tokenizer, `problem_type` never passed):

| | 2026-07-29 | **2026-08-01** |
|---|---|---|
| p50 / p95 / max | 217 / — / 684 | **183 / 396 / 1350** |
| over 512 | 94 (2.01%) | **24 (0.03%)** |
| stages with ANY draw over 512 | 40 | **4** |
| stages overflowing >=50% | 20 | **0** |

**All 13 stages listed above now measure 0 over 512** — independently
re-confirmed here at 200 draws each. But they sit on the edge: 60.5 max 511,
78.9 max 509, 62.7 max 504, 84.3 max 500. **Band headroom (512 − p95) is now
positive everywhere but thin: 78:13, 83:16, 60:20, 62:25, 80:25, 84:32.** Any
trace-lengthening change to those bands goes straight over.

**The overflow MOVED, it did not disappear** — and the new locations are the
foundations, which no prior audit examined:

```
   3.13  21/200 over  max  637     <- NEW
 4.10.5   7/200 over  max  535     <- NEW
   23.1  12/200 over  max 1360     <- D-13
  16.11  12/200 over  max 1360     <- D-13
   16.3   3/200 over  max 1215     <- D-13
```

**One correction to the sub-agent report:** it stated 34.16/34.17/34.18 "no
longer exist". They do — all three are registered and present in
`SUBSTAGE_CONFIGS`, and all three measure 0/200 over with max 487-499. Do not
delete them from tracking.

**Unverified:** no training step was run; the answer block surviving is verified
at the shard-tensor level, not at the loss level. The resample rounds' throughput
cost under a real warmup was not measured (3.13 redraws ~23% of a shard once).
The parallel `ProcessPoolExecutor` warmup path's telemetry merge is unit-tested
only. The `ShardManager` cross-check ran with certification off.

**Bearing on number-space widening.** This bounds it. Corpus median uses 42% of
budget (p50=217), so most stages have ~295 tokens of headroom for larger
numerals and richer number kinds — but the 12 bands listed above have **negative**
headroom and must get shorter before they get wider.

---

### D-10 — `max_digits` is accepted and discarded by every band-12-84 generator

**Stages:** all 797 in bands 12-84.

**Files:** `generators/base.py` (`ProblemGenerator.generate` declares the
keyword), every band-12-84 generator class (declares it in the signature, never
reads it), `datasets/shard_manager.py:891-896` (passes it in from the stage
config).

**Status:** **CLOSED — WILL NOT FIX (maintainer ruling, 2026-08-01: *"don't do d-10
at all"*).** Neither honour nor delete. The parameter stays exactly as it is:
declared in the signatures, passed by `shard_manager`, ignored by 344 of 348
pairs. **The trap is GATED, which is what makes leaving it safe** — see the gate
note below. Do not re-raise this; see the rulings section.

Also recorded before closing: **this entry's own claim about bands 1-11 was
wrong**, and that correction stands regardless of the ruling.

> ### CORRECTION 2026-08-01 — the hook is inert in bands 1-11 TOO
>
> This entry says the parameter is inert above band 11 but "populated and
> honored" down in the foundations bands. **Measured: it is not.**
>
> The measurement below tests the *decisive* direction. Widening a cap that is
> not binding legitimately changes nothing, so widening proves nothing — the
> test is to cap a generator at ONE digit and ask for its largest numeral:
>
> ```
> (stage, generator) pairs whose config sets max_digits : 348
>   honour a 1-digit cap                               :   4
>   IGNORE it entirely                                 : 344
>   ignoring, by band: 2:59 3:30 4:35 5:31 6:135 7:7 8:7 9:9 10:13 11:19
> ```
>
> So `max_digits` has essentially no effect anywhere in the curriculum, not just
> above band 11.
>
> **A nuance that changes the fix, and is why "delete the keyword" is probably
> the right call:** for many of these the parameter is not merely ignored, it is
> *meaningless*. `10.1 inscribed_angle_10_1` yields 358 — a degree measure, not
> an operand width — and clamping an inscribed-angle stage to one-digit angles
> would be nonsense. The defect is that **a config can ask for something the
> generator has no way to provide and nothing says so.**

**Gate. SHIPPED:** `tests/generators/test_max_digits_is_honoured.py` — a
two-way ledger of the 344 inert pairs. Adding a new inert config fails; so does
repairing one without shrinking the list. Mutation-verified in both directions
(dropping `10.1::inscribed_angle_10_1` fails as "newly inert"; adding a bogus
entry fails as "now respects max_digits"). This does not fix the trap, but it
makes it impossible to walk into silently, which was the actual harm.

**Severity.** The per-stage numeric-width hook is fully plumbed and completely
inert above band 11:

- `SUBSTAGE_CONFIGS`: `min_digits` set on **1103/1103**, `max_digits` on
  **306/1103 (27.7%)**. Every one of the 797 bands-12-84 configs is
  `(min_digits=2, max_digits=None)`. The populated ones are all bands 1-11
  (`(1,2)`×77, `(2,4)`×58, `(1,3)`×51, `(1,4)`×38, `(1,6)`×9).
- `shard_manager` reads them from the stage config and passes them to
  `generate(max_digits=…, min_digits=…)` on every draw.
- 90 band-12-84 stages' generator classes *mention* `max_digits` — **in the
  signature only.** Example: `VietaTransformStage12Generator.generate` declares
  `*, max_digits=None, min_digits=None, **kwargs` and the string `max_digits`
  appears exactly once in the entire class, on that line.

**Evidence (measured 2026-07-29).** Drew 40 samples per stage at
`max_digits ∈ {None, 4, 6}` and took the largest absolute numeral in the answer:

```
   stage  generator                        @None    @4    @6   responds?
    12.1  hidden_factorization_12_1           12    12    12   no
    12.3  vieta_transform_12_3               132   132   132   no
    12.8  identity_construction_12_8         970   970   970   no
    13.2  cauchy_engel_13_2                  540   540   540   no
    13.6  symmetric_reduction_13_6           400   400   400   no
    ...
  responded to max_digits: 0/14 sampled
```

**Why this is a trap.** Nothing asserts the parameter has an effect. Setting
`max_digits: 6` on a band-40 config is a one-line change that reads as a
successful number-space widening, produces byte-identical training data, and
fails silently — there is no error, no warning, and no test. Anyone attacking
§3c the obvious way will "fix" number space and change nothing.

That the foundations bands measure 3-4x richer on magnitude, decimals and
radicals than 12-84 is consistent with this: down there the hook is both
populated *and* honored.

**Fix.** Not "populate the configs." Either honor the keyword in each generator
or delete it from the signatures — an accepted-and-discarded parameter is worse
than an absent one. The real number-space work needs a shared draw utility
(there is none today: `utils/` holds only `exact_linear.py`,
`exact_linear_algebra.py`, `exact_polynomial.py`, and generators carry **4,513
raw `randint`/`choice`/`randrange` sites** with hardcoded literal ranges —
`randint(1, 9)` ×142, `randint(1, 5)` ×110, `randint(1, 6)` ×96).

**Gate.** A test that, for every generator declaring `max_digits`, asserts the
drawn numerals actually respect it. Any generator that cannot must drop the
keyword.

---

# What comes after all of the above is completed

### D-15 — bands 71-84: the QUESTION states the answer on 26 stages, 8 of them always

**Stages:** 100% of draws — 71.8, 71.10, 73.1, 73.4, 73.5, 77.8, 78.3, 78.9.
>=50% — 79.6 (95), 80.3 (88), 80.1 (85), 80.7/80.8 (83), 80.2 (82), 79.4/77.5
(68), 83.6 (65), 79.2/76.1 (63), 77.7 (58), 78.1 (57), 82.3 (55), 72.8 (53),
81.4/77.6/72.4 (50). 54 stages leak on at least one draw; **26 at >=50%**.

**Files:** the `surface = ...` assignment in each builder branch —
`verified_goal_breadth.py` and `_c1.._c4`. `verified_goal._question` (line 671)
interpolates `data["surface"]` straight into `question_template`.

**Status:** **FIXED 2026-07-31** (the maintainer: *"WE need to address that"*). See the
resolution section at the end of this entry for what was measured after.

**Severity:** the highest-severity class we have, and it is the whole point of
the answer-weighting. `80.8` asks *"validate the construction data E[X]=-1/2"*
and answers `E=-1/2`. Answer tokens carry 10-15x weight, so the cheapest way to
cut loss is to copy the substring — the derivation never becomes causally
necessary, which is the `tf_accuracy` high / `gen_em` low signature. For the RL
stack it is worse: `final_answer_exactness` is a live reward route and a copyable
answer is directly reward-hackable. **Accuracy on these 26 stages is not
evidence of learning.**

**Evidence:** measured 2026-07-31, 121 stages x 60 seeded draws through
`generate(_rng=...)`, flagging draws where the answer's value part (after `=`,
length > 1) appears verbatim in `question_template`. Found while fixing the
`goal:` ceremony line, not by a sweep — the sweep is this entry.

*Caveat, do not act on the raw list:* `81.1`/`81.3`/`81.4`/`72.4` (~50%) are
verdict stages answering `metric`/`connected`/`compact`, where the question names
the predicate under test. That is CLAUDE.md's **claim-echo** category —
deliberate, not a defect — and the same detector flags it. Hand-check each stage
before repairing; the 07-24 audit's three-way split (72.6 real / 9.2 deliberate /
26.1 false positive) is the precedent.

**Fix:** the surface exists to disclose the *givens*. Where it currently carries
the certified answer, replace it with the input the answer is computed FROM
(80.8: the atom/measure table, not `E[X]`). This is the same repair shape as the
78.2 D-11 work. Note the interaction with the 512 ceiling: the surface renders
twice (question + `given:`), so a longer surface costs double — but the envelope
just gave back ~24 tokens per trace (see below), so there is room now.

**Gate:** extend `tests/generators/test_verified_goal_goals.py`. It already
asserts the `goal:` line does not carry the answer value; the same assertion
against `question_template` is the gate, and it is the detector that produced
this entry.

#### RESOLUTION 2026-07-31

Repaired in ~40 builder branches across `verified_goal_breadth.py` and
`_c1.._c4`. Measured after, 121 stages x 120 seeded draws:

| | before | after |
|---|---|---|
| surface states the answer, >=50% of draws | 24 | **1** |
| surface states the answer, 100% | 9 | **1** |
| question states the answer, >=50% (formatted, post-spin) | 27 | **4** |

The one remaining surface hit is **78.3**, an argmax over a candidate list the
question must enumerate — the 26.1 false-positive class, exempted in the gate
with a written reason and a companion assertion that its answer set has not
collapsed. The four remaining question-level hits are 78.3 plus **72.4 / 72.8 /
81.4**, where the stage TITLE contains the predicate word (`intervals and
compactness` -> `compact`). Those measure at exactly the verdict's base rate
(0.50 on a 2-answer stage), not 1.0, which is the arithmetic signature of
claim-echo rather than a leak — a real leak scores 1.0.

**The original list was an undercount in two directions.** The detector compared
raw strings, so it missed **72.6**, whose surface read `min=3, max=21` against
an answer of `min=3,max=21` — one space apart — and it could not see a compound
answer whose parts were separated in the surface (79.8). It also could not see
verdict words: **72.5** stated `gate=False` and answered `IVT_na`, **79.1/79.3**
stated `valid`/`invalid`, **77.3/77.4/77.7/78.1** each stated their own rejection
verdict as a given. All are fixed; the shipped detector strips whitespace and
handles compound answers.

**Three stages needed more than a surface rewrite:**

- **80.8** disclosed none of its three checks' inputs, so removing the leak left
  it ungrounded. Its `total_expectation` check also drew P(B_i) and E[X∣B_i]
  from thin air and rendered a SECOND quantity called `E[X]` that was not the
  answer — harmless while the answer was copyable, fatal once it was not. The
  partition is now the atom split, so the tower law recomputes the integral's
  E[X] and the assembly actually assembles.
- **82.3** stated only `square/{n}` once its verdict clause was removed, i.e.
  never said WHICH square. All four maps are now in the question.
- **76.1** could not be fixed at all as posed: the op contract requires p(x0)=0
  and hence y(x0)=C, so C is the only rational value y takes anywhere in that
  family — the question cannot both ground the initial condition and withhold
  it. The asked quantity moved one derivative along to y'(x0)=C*p'(x0), with p
  built from integer roots so x0 can be nonzero. Four coordinated sites:
  generator, renderer, oracle answer-binder, and the independent recompute in
  `test_steps_c2.py`. Answer spread 19 -> 92 distinct, 5.6% mode.

**Gate shipped:** `tests/generators/test_question_does_not_state_the_answer.py`
— 168 tests, 2.1s. Two tiers: a rate ceiling over all 121 stages, and a
per-stage table of the exact strings that leaked so a partial reintroduction
cannot hide under the threshold. Mutation-verified: restoring 80.8's and 72.6's
old surfaces produces 4 intended failures.

**Verified:** `pytest tests/ -q` 4000 passed / 0 failed (3832 before, +168 new gate); 4840/4840 samples
certify under `olympiad_certified` with 0 gen/cert errors; 0/121 over the 512
token ceiling at 3000 draws each; 0/121 stages where one question carries two
answers at 3000 draws each (the D-11 gate — several repairs removed information
from surfaces, and that is what would have caught an over-removal).
**Unverified: no training step has run against the changed generators.**

One budget pin was raised, deliberately: `_TOLERATED["76.1"]` 400 -> 465 in
`tests/generators/test_steps_c2.py`, because the repair bought two more
derivation lines rather than a bigger instance. Worst case measured over 20,000
draws is 454 against the real ceiling of 512, 0 draws losing or clipping the
answer block. The quadratic-only variant was measured too (403 tokens, 58
answers) and still would not fit under 400, so shrinking the instance was not
available. Reason recorded at the pin.

**Related, already DONE 2026-07-31 (not deferred):** the `goal:` line of all 121
stages read `goal: certify verified_<family>_<band>_<n>` — the generator's own
name, byte-identical across every sample, with the stage index sitting in the
trace as a memorisation handle. Replaced by objectives registered beside each
op's renderer (`verified_goal_steps.render_goal`). Dropping the three redundant
copies of that family string (`goal:`/`case:`/`prove_leaf:`; `given:` keeps one)
also fixed a pre-existing structural overflow: **80.8 was 514/512 and clipped
17/3000 answer blocks, documented in-code as unfixable by shrinking the
instance** — the tokens were being spent on the stage's own name. Now 505.

---

### D-16 — the question's WORDING predicts the verdict
Stages:   **ABOVE band 80: all 16 FIXED 2026-08-01** — 81.1, 81.3, 81.4, 81.5,
          82.1, 82.2, 82.4, 82.5, 82.7, 82.8, 83.1, 83.2, 84.2, 84.3, 84.8,
          84.9. **Below band 80: 74.9 and 79.3 remain** (see the remainder
          section — hand-checking cleared 75.4 and 78.8 out of this class).
Files:    `verified_goal_breadth_c4.py` (all 16), plus `_ops_structure.py`,
          `_answer_bind_c81_84.py` and `verified_goal_steps_c4.py` for 82.4/83.1
Status:   **FIXED above band 80** (the maintainer, 2026-08-01: *"fix the ones that are
          greater than 80. Document the rest"*). Repaired by two subagents in
          isolated worktrees; both diffs three-way merged from an identical
          verified baseline and re-verified in the main tree, not accepted on
          the agents' own reports.
Severity: The two lanes of a verdict stage are DESCRIBED in different words, so
          the answer is readable from vocabulary without doing the work — the
          derivation never becomes causally necessary, which is the same harm
          as an answer leak arriving by a different route. 82.5's accepting lane
          says `relabeling`/`composable`/`objects`; its rejecting lane says
          `declared`/`gf`/`at`/`x0`. 81.4 says `space`/`points` against
          `cover`/`subcover`/`misses`. 84.8 says `matches` against `stale vs`.
Evidence: `scratchpad/token_tell.py`, 121 stages x 400 draws, DEDUPLICATED BY
          QUESTION (without that, repeat draws of one instance vote as if they
          were independent samples and the output is meaningless). 41 stages
          carry a token that appears in >=15 distinct questions and always with
          the same answer; 23 of those are alphabetic lane words rather than
          numerals. Hand-checked 5 of the 23: **72.2 and 72.8 are NOT defects**
          (an undefined `f(a)` genuinely forces the classification — the 26.1
          class), and **84.7 belongs to the existing label-answer class**, not
          this one. So ~20 need repair and each needs hand-checking first.
Fix:      Express both lanes through ONE surface template stating the same
          fields, as 82.3 now does — then the verdict requires composing. Every
          one costs tokens and must be re-measured against the 512 ceiling.
Gate:     `tests/generators/test_question_phrasing_is_not_a_tell.py`. The three
          worst are pinned `xfail(strict=True)`, so repairing one XPASSes and
          FAILS the suite until it is taken off the list — a known-defect list
          that silently absorbs a fix is how debt becomes permanent.

**Two members of this class were fixed on 2026-08-01, not queued**, because
both were causes rather than instances:

1. **`p_bad` (82.3) — introduced BY the D-15 repair.** The builder broke a
   commuting square by writing an impossible label. That was invisible while
   the surface announced `broken@witness=`, and became a 100% shortcut the
   moment D-15 made the question state all four maps: the answer was `broken`
   exactly when the token `p_bad` appeared. 82.5 had already been fixed for the
   identical defect (`x_bad`), which is the argument for a gate rather than a
   one-line fix. Now uses the other real p-label; verdict split 1003/997 over
   2,000 draws.

2. **`flavor`/`view` in `verified_goal._question` — all 121 stages.** Both words
   were `signature % n` over the surface: **a hash of the instance, printed in
   the question.** An accepting surface obeys a constraint a rejecting one
   violates, so the lanes do not hash uniformly and a bucket can line up with
   the verdict — measured on 82.3 over 2,101 distinct questions, the word
   `certificate` meant `broken` **83/83** and `ledger` 92%. The model never has
   to compute the hash; the hash's OUTPUT is a word it can read. Now mixes
   `rng.randrange` in, as the neighbouring `template` line always did. Most
   skewed flavor afterwards: 0.546 against a 0.50 base rate. Side effect:
   distinct questions per stage went **2,101 → 18,109**, because the phrasing
   was previously pinned by the instance.

#### What the above-80 repair actually required (2026-08-01)

Rewriting the wording was the smallest part. **Three of the sixteen were not
wording bugs at all**, and deleting the words alone would have left each worse:

- **82.4 had exactly ONE possible answer per lane.** `_b_82_4` returned
  `checks[0]["kind"]`, so `pairing_ok`/`copair_ok` *was* the construction's own
  name — the guaranteed-100%-accuracy class. The lane cannot be withheld either,
  because it fixes the trace shape. So the **answer** moved instead of the
  question (the 76.1 repair again): report ⟨f,g⟩ or [f,g] **at a disclosed
  element**, across four sites — builder, `_product_pairing` (now verifies
  `query` is in the domain, so the binder rests on verified fields), `_b_82_4`
  (recomputes from f and g), and the surface. **2 answers → 60, modal 3.4%.**
- **83.2 and 84.3 were UNGROUNDED** — 83.2 never stated its design rows or `y`,
  84.3 never stated `f` or `g`. Both needed the instance ADDED, not removed.
- **83.1's last derivation line disagreed with its own answer.** The eigenvalue
  renderer always printed `(tr+√D)/2` first, so `λ=(8±16/3)/2=20/3,4/3` sat
  under the answer `eigs=4/3,20/3` — reversed — while `λ=(2±2)/2=2,0` under
  `eigs=2,0` was not. **Whether the trace matched the answer depended on which
  lane drew the matrix**, making the reordering an unstated convention that could
  only be memorised, at the 10-15x weighted answer tokens. Now prints in the
  payload's order using `∓` when ascending: 0 mismatches over 3,000 λ lines, and
  no answers merged because the fix is in the trace, not the answer.

Also fixed along the way: **81.1, 81.5 and 82.7 had degenerate instance pools**
(81.5's entire stage was two hand-built instances), so stating their tables
without widening them would have frozen a fixed corruption site.

**Known residuals, carried deliberately:**
- ~~**83.1 (505/512) and 84.3 (502/512) have 7-10 tokens of headroom.**~~
  **PARTLY RESOLVED 2026-08-01 — and the reason is worth generalising.** 84.3's
  10 tokens became 61 (worst 451) and 83.8's 8 became 33, from ONE lever:
  `restate_surface=False`. Both were printing their instance twice — once in
  the question, once in the `given:` echo — and the echo is a substring of the
  question on 300/300 draws, so it disclosed nothing.

  **Look for the echo before you accept a stage as token-bound.** It is worth
  more than its own length on any stage with a print budget, because a
  double-printed surface makes the budget charge two characters for every one
  the mathematics needs: 83.8's `_pm_one_cost` was literally weighted `2 *
  digits(surface)`. Correcting that weighting and re-calibrating took the
  instance pool 61 → 119 and the answer space 37 → 66 with no derivation line
  touched. 83.1 is unaffected (it has its own `_ZERO_MEAN_INSTANCES`; measured
  505 worst both before and after, 115 answers both ways).

  **84.3 did NOT get a widening, and the measurement is the useful part.** S_3
  → S_3 ∪ S_4 (36 → 612 permutation pairs) costs +82 tokens against the +51
  reclaimed: worst 527, and 246 of 437 n=4 draws lose their answer block. The
  next lever is off the stage — the `fact:` table in `finite_compose_eq` is
  shared with 82.1/82.2/82.8/84.9, and `prove_leaf:`/`check:`/`verified_by:`
  is shared by all 121 stages of 71–84. **That scaffold is a band-wide token
  project worth filing on its own**: 3 lines × 121 stages, of which
  `verified_by:` restates `check:`, and `prove_leaf:` alone is what the oracles
  parse (37 sites).
- **84.2's theorem bank went 3 ledgers → 9** (16 → 44 instances, 6 → 18
  answers, 325 → 351 tokens of 512). The earlier note "those two entries belong
  in the renderer, which this file does not own" is discharged: the bank lives
  in three tables that must agree — builder `_LEDGERS`/`_LEDGER_EVIDENCE`,
  renderer `_HYPOTHESIS`/`_EVIDENCE`/`_CONCLUSION`, oracle `_LEDGER_NAMES` —
  and every way they drift is silent (an unmapped hypothesis is *skipped* by
  the renderer; an unmapped set degrades the gate to `⋀ᵢHᵢ=1`; an unmapped
  precondition tuple makes the oracle `_Skip`, so the answer stops being
  independently checked while certification still says PASS).
  `tests/certification/test_hypothesis_ledger_tables.py` is the gate;
  mutation-proved against all four drifts.
- **All three stages are still flagged by `audit_canned_instances.py` and that
  is expected.** 83.8 119 instances / 5.9%, 84.2 44 / 2.2%, 84.3 36 / 1.8%
  against a >500-in-2000 threshold. The threshold does not fit a stage whose
  complete mathematical space is 36 — see the ruling below.
- **83.2's rank-deficient lane is now "all three regressors equal"**, so the
  criterion learned is narrower than general column proportionality. Generalising
  it needs `_ols_check`, which 83.7 shares.
- **84.3's answer strings now mean something slightly different**
  (`inverse_reversal_holds` = the un-reversed candidate happened to work, i.e. f
  and g commute). The strings are pinned by `_b_84_3`.
- **84.8's collision audit has INSUFFICIENT POWER** (18 repeated questions in
  6,000): "the answer is a function of the question" is unrefuted there, not
  established.

#### D-16 remainder — the stages BELOW 80, hand-diagnosed 2026-08-01

The maintainer split the work at band 80: everything above it is being repaired now,
everything below is documented here. **Hand-checking the four sub-80 candidates
moved two of them out of D-16 entirely** — the flag was right that something is
wrong, but wrong about what, so do not repair these with the D-16 recipe:

| stage | tell tokens | diagnosis |
|---|---|---|
**BOTH REPAIRED 2026-08-01.** The diagnoses below were hand-confirmed before
repair (403 distinct questions carrying `lhs_deg`, every one answering `not_O`;
304 carrying `tau`, every one `dimensionless`) — so the 4-of-4 triage was
2-for-2 on the two it called real.

**Each hid a second defect the diagnosis did not name:**
- **74.9's rejecting lane had an instance space of TWELVE questions.** Removing
  the tell required *widening* it, not just rewording. Both lanes now share one
  schema and the lane is decided by a **rendered** comparison
  (`gate: deg(p)=2≤2`) rather than a silent branch; accepting draws take slack
  0/1/2 so the gate learned is `≤`, not `==`. This needed an oracle change —
  `bound_deg` now appears in the question, and **an unverified field in a
  question is a hole**, so `_ops_discrete._big_o_witness` recomputes `deg(p)`
  from the coefficients rather than trusting the payload.
- **79.3's `q·q⁻¹` lane was UNGROUNDED** — it never stated the dimension
  vectors, yet the trace printed `d_1=(0,3,−1,0)` read out of a `_DIMS` table
  the question withheld. Stating the vectors fixed a second defect for free.
  Vectors are now drawn from a pool containing each dimension, **its inverse**,
  and the zero vector, so a negative exponent is not itself evidence of a lane.

Measured: distinct surfaces 433 → **597** (74.9) and 29 → **540** (79.3) per 600
draws; tokens 345 → 382 and 265 → 301 (now registered in
`test_token_budget_repair.py::REPAIRED`, which they were not); certification
**400/400 C2, poisoned=0** on both; **0 collisions** over 8,000 draws keyed on
the `cert_payload` surface.

**Note the gate's blind spot, stated by the repair itself:** the generic token
tell-detector cannot see 79.3's *operator* tell, because `*` is not a word
token. A schema-specific test asserts each operator produces both verdicts.

**Residual, deliberate:** 79.3's add lane teaches `dimensionless ⟺ the two
vectors are equal`, and equal only ever means zero — the corpus never shows
"consistent but dimensional". Generalising is blocked on the shared
`dim_vector_check` renderer, whose `∈𝔻` verdict means *consistent*, not
*dimensionless*; 79.1 and 79.5 share it. Same shape as the 83.2 residual.

| **74.9** | `lhs_deg`, `rhs_deg` | **REAL D-16.** The lanes use different question SCHEMAS: the `not_O` lane states `lhs_deg=4, rhs_deg=3` and nothing else, every other lane states `p coeffs=…, replay_to=…`. So `lhs_deg` present ⇒ `not_O`, without ever comparing 4>3. Fix: one schema for both — always state the polynomials, let the degree comparison be the work. |
| **79.3** | `tau` | **REAL D-16.** `theta + density, [theta]=[0,0,0,0]` ⇒ `not_dimensionless`; `flow * flow^-1` ⇒ `dimensionless`. Two different surface shapes for the same question. Fix: always state the expression AND its dimension vectors. |
| **75.4** | `aaabbb`, `axb`, `aaxbb`, … (8) | **NOT D-16 — small instance pool.** The tell tokens are the input words themselves. The answer IS a function of the word and computing it is the whole task; the words only look predictive because the generator draws from ~8 of them, so each recurs with its (correct) answer. Belongs with **D-12**. Fix: widen the word pool, not the wording. |
| **78.8** | `ux`, `vy` | **NOT D-16 — constant answer per class.** Only three hypothesis classes are ever drawn (`{x>=t}`⇒VC=1, `{a<=x<=b}`⇒VC=2, `{ux+vy>=w}`⇒VC=3) and VC dimension is a property of the class, so naming the class is a necessary given that happens to fix the answer. This is the label-collapse class (cf. stage-14 audit), not a vocabulary tell. Fix: make VC depend on the drawn instance, or add classes. |

**The numeral-only flags are not being actioned and probably should not be.**
71.7, 71.9, 71.10, 73.6, 73.7, 77.2, 77.3, 77.4, 77.7, 77.8, 78.1, 78.2 (and
above the line, 81.8, 83.4, 83.5, 83.8, 84.4, 84.5) flag only on bare numerals
— e.g. 71.9's `3` always accompanying `R=3`. That is the computation reading
back, not a tell: the ratio in the question determines the radius, which is the
point of the stage. Verified by hand on 72.2/72.8, where the word `undefined`
flagged and turned out to be load-bearing mathematics (an undefined `f(a)`
genuinely forces the `removable` classification — the 26.1 class). **84.7 is
also cleared from D-16**: `even`/`odd` predicts the answer because the answer is
a coarse label (`n2=0 mod 4`) rather than a computed value, which is the
label-answer defect, not this one.

**Method note for whoever picks this up:** the alphabetic-word-vs-numeral split
that produced the "23 lane words" number is a HEURISTIC and it misfired on 2 of
the 4 sub-80 stages in both directions. Hand-check before repairing; the flag
tells you where to look, not what is wrong.

**Read this before trusting any question-keyed audit in 71-84.** Question
diversity is now ~8.6x higher, so a collision test keyed on the rendered
question loses most of its power. Key on the surface decoded from
`cert_payload` instead — `scratchpad/surface_collision_7184.py` does, and it
has power on 117/121 stages where the question-keyed version had 112.

---

## The NLP bridge — parse real math datasets into our IR, verify the parse against the answer key

**The maintainer's design, 2026-07-29. Status: DESIGN. Nothing built, nothing measured.**

Take large existing natural-language math datasets — GSM8K, Hendrycks MATH,
AIME-style competition sets — and **parse each problem into the algebraic
notation we already handle**, then generate a trace for it with the existing
verified machinery. Because those datasets ship an **answer key**, the key
confirms the parse: if our generated derivation lands on the published answer,
the parse was (probably) right. Problems that resist the deterministic parser get
handed to something more sophisticated.

This is the phase the whole repair queue is clearing the ground for. It is not a
repair item; it is what the repaired curriculum feeds into.

### Why this is the right move — three reasons, heaviest first

1. **The answer key is a *parse* oracle.** Semantic parsing normally has no
   automatic verification — confirming that a parse means what the sentence
   meant needs a human. Tying it to a known answer makes the check end-to-end
   and free. It is the same trick as our certification oracles, moved one stage
   upstream.
2. **Real prose around our symbols — the inverse of every bridge we have
   built.** Wordbridge, `react_bridge`, the 2.9x stages were all *our* prose
   around *our* symbols: synthetic NL imitating the human distribution. This is
   the human distribution itself. The manifold argument says this phase exists to
   train an **encoder** from high-entropy prose into the low-entropy derivation
   space, and phrase banks cannot manufacture that entropy. It also directly
   corrects the §3f defect — bands 12-84 currently teach "a math question is a
   prose frame plus `key=value` pairs," a prior no word problem takes.
3. **Parse failures are a curriculum gap list.** The 443-atom manifest
   (`configs/atoms/*.yaml`) is currently a list we wrote. Coverage measured
   against real problem distributions turns it into a measurement, and the
   unparseable residue is a *prioritized* atom wishlist rather than an
   imagined one.

### The central risk: answer-match does NOT imply correct parse — this is D-8's shape

A problem whose real computation is `3×4+2=14`, misparsed as `2×4+6=14`, matches
the key and yields a confident trace teaching the wrong derivation. GSM8K answers
are small integers, so lucky collisions are not rare. **Right answer, wrong
derivation, certifies clean is exactly D-8 above** — measured there at 516/600 on
6.11 — and here the validator *is* the thing that passes. Answer tokens carry
10-15x weight, so a lucky-collision item teaches a magic jump at full strength.

The strongest available mitigation is **metamorphic / perturbation testing**,
which is the same move as D-1's discrimination gate:

> Change a number in the NL problem, recompute what the ground truth *should*
> become, re-parse, and require the answer to move correctly. A parse that hit
> the key by luck will not track the perturbation; a parse that is a genuine
> function of the question will.

Two structural checks stack on top for almost nothing:
- **Every given must be consumed.** An unused number in the problem is a strong
  misparse signal.
- **No invented numerals.** A number in the trace that is neither in the question
  nor a derived intermediate is a red flag.

**Perturbation also defeats contamination, which is why it is not optional.**
GSM8K and MATH are in every LLM's pretraining, so an escalation parser may
*recall* the answer rather than parse the problem — and then the answer-key check
passes trivially and tells us nothing about the parse. A perturbed problem is not
in its memory. Perturbation is the highest-value single component of this design.

### Contract requirement: one canonical parse per question, cached

A real word problem often admits several valid orderings (total-first vs
per-unit-first). If an LLM parses the same question two ways across runs, the
corpus has **same-question → different-trace-shape**, the exact non-unique target
the pretraining contract forbids. The dataset is a fixed finite question set, so
this is manageable: **parse once, cache keyed by question hash, one canonical
trace per question forever.** The discipline only gets hard under augmentation —
spun prose or perturbed numerals regenerate the trace, so canonicalization has to
survive augmentation. Decide this before building, not after.

### The tiers are not one pipeline — do not blend them

| Source | parse rate (expected, UNMEASURED) | derivation inside our atom set? | verification strength |
|---|---|---|---|
| GSM8K | high | yes — linear arithmetic | **strong**: answer + perturbation |
| MATH L1-3 | medium; LaTeX-heavy | algebra/NT likely, geometry & counting harder | strong where parseable |
| MATH L4-5, AIME | low — **the parse IS the solution** | no | **weak — distillation, not verification** |

For the hard tier, an LLM that can parse an AIME problem into a correct
derivation is an LLM that can solve AIME; trusting its chain is **distilling, not
verifying**. The key still verifies the *answer*, but the chain is unverified.
That is legitimate PaD-style distillation and is already in our notes as a
strategy — it is simply **not the same claim**, and blending it into the verified
pile would launder it. Label the tier in the corpus and decide weighting per tier.

### Bonuses

- **Number space for free.** GSM8K is money, percentages, rates and quantities —
  decimals in (0,1), realistic magnitudes: exactly the space §3c measured as
  missing (12-84 has 119 (0,1) answers, **all** fractions, zero decimals). Real
  human problems carry the number distribution we lack. This **shrinks** the §3c
  peppering work rather than adding to it.
- **An external benchmark.** With split discipline (train on train, never touch
  test), curriculum transfer becomes a number instead of an argument. It plugs
  into an existing gate — the `react_bridge` run was already measured against
  GSM8K test vs wordbridge 1.14%.
- **It composes with the old direction, it does not replace it.** Our 1,108
  stages are *verified derivations + synthetic prose*; this is *real prose +
  answer-checked derivations*. Each covers the other's weakness. Run both.
- **Round-trip as a cheap third signal.** Render the IR back to prose and ask
  whether it is the same problem. Weak (a model judging its own paraphrase) but
  nearly free.

### Where it lands

**The relaxed-budget derivation post-stage, not the d512 curriculum.** Real prose
plus a full derivation will not fit under 512 — **D-9 above** shows 40 stages
already overflow with *no* prose at all, and 13 lose their answer block outright.
Per the manifold plan the post-stage runs larger seq / smaller batch, and model
attention is linear, so long derivations are affordable there.

### De-risk before building anything

Three numbers on ~500 GSM8K train items:

1. **parse rate**
2. **answer-match rate | parsed**
3. **perturbation-survival rate | matched**

Then the number nobody will otherwise get: **hand-read 30 answer-matched parses
and estimate the lucky-collision rate.** That figure decides whether the pipeline
is sound, and it is the one measurement the pipeline's own oracle cannot produce
— which is exactly why it must be done by hand.

### Open questions

- Is the parse target the typed IR from `PLAN.md`, or something new? (Assumed the
  former; not re-read.)
- Do units live in the IR? Word problems carry them; GSM8K answers are bare
  numbers. Likely: units in the question, dropped at the answer, optional in the
  trace.
- Provenance: GSM8K and MATH are MIT; scraped AIME sets are MAA/AoPS material and
  murkier. Worth knowing, not blocking.

---

### D-20 — 39.11 printed a 3-step recurrence as one low-endian line — REPAIRED
Stages:   39.11
Files:    generators/abstract_algebra/rings.py:_b_poly_div, mathlib/polynomials_mod.py:long_division
Status:   DONE (uncommitted 2026-09-01; the maintainer asked for the rewrite directly, so not queued first)
Severity: q was one `eval: q=(2,5,3)` line, low-endian, so the first token emitted
          was q_0 — the LAST value of the invert-then-recur chain. The whole
          division had to complete in hidden state before any output token, and
          the `check:` restated f without multiplying. Memorisable as a mod-p
          table of a few thousand instances; not learnable as division.
Evidence: read from the builder and two live samples (stage 39.11 shard dump,
          2026-09-01 22:56). Convergence on the old shape NOT measured in wandb.
Fix:      inverse of lead(g) shown once; one `eval:` + one `sub:` per degree of
          f down to deg g (zero-lead degrees kept so the shape is fixed by the
          question); `rw:` collects; `eval:` expands q·g term by term; `check:`
          adds r. Worst 484/512 over 1500 draws at difficulty 1.0 (first cut
          restated the running remainder on each `sub:` and put every deg-3 draw
          over, worst 550). Details and alternatives:
          .agents/notes/implemented/bug-fix/2026-09-01-stage-39-11-streamed-long-division.md
Gate:     tests/generators/test_stage39_11_streamed_division.py (shape, order,
          remainder chain, term-by-term check, non-constant body);
          test_token_budget_repair.REPAIRED["39.11"]; mathlib long_division tests.

---

### D-21 — side findings from the 2026-09-04 trace-metadata eyeball sweep (answer leaks, magic jumps, notation)
Stages:   21.3, 19.13, 19.9, 80.6, 84.9, 46.4, 43.2, 48.3; notation on 23.3, 35.2, 24.15, 77.1, 73.5
Status:   QUEUED (found while reading traces for metadata tags; not fixed)
Severity: answer leaks and one magic jump on consumed bands; grader hazard on 48.3
Evidence: eyeball agents over a 4-draw dump per stage, 2026-09-04
          (scratchpad/findings/eyeball_bands_*.json in the session; the
          metadata half is fixed in
          .agents/notes/implemented/bug-fix/2026-09-04-trace-metadata-sweep.md)
Items:
  - 21.3 asks "report PA" and `given:` states PA=50 verbatim.
  - 19.13 asks for angle_C and the `claim:` line states angle_C=45.
  - 19.9 `derive_property` prints `160+20=180` where 20 IS the answer and
    is never derived.
  - 80.6 the image is stated before it is computed (D-15 shape).
  - 84.9 the composition order g∘f is not disclosed by the question.
  - 46.4 asks for the preimage count of y; 3 of 4 draws never use y, so the
    trace shape is not fixed by the question.
  - 43.2 draw 3: `eval: a_2=0+3=3, a_3=3+3=6` then `eval: a_5=6+9=15`;
    a_4=9 is never derived (magic jump).
  - 48.3 body uses U+2212 (`cross=2·(−1)−4·1=−6`) and the answer ASCII
    (`not_parallel:cross=-6`); the grader folds dashes since 2026-07-25 but
    the trace teaches two glyphs for one operator.
  - Python literals inside traces: 23.3 `case: pairwise_compatibility=[(0, 1,
    True), …]`, 23.11 `solution_candidates=[(2, 1)]`, 35.2 `wit: ('a',
    'w')∈S` (35.8 writes the same object as `(a,c)∈R`), 24.15 `check:
    lean_normal_form raw="4*x-4==-8*x+12"`, 77.1 `round_half_up(…, dp=2)`,
    73.5 bare `False`.
  - Duplicate draws in a 4-draw sample on 21.1/21.2/21.3/21.5/21.6/21.7/
    21.9/21.10/21.14 (draw 3 repeats draw 0 or 1): small instance pools.
Not queued (rulings already cover them): band 29 (fixture-backed), band 57
(retired), duplicate-lane stages in 34/38/40 (wrapper-that-wraps-nothing
section in CLAUDE.md).
