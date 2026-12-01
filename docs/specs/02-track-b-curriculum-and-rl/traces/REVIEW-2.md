# Review 2: STYLE v2.1, the 19 family files, the linter and the emitter

Reviewer: Reviewer-2 (adversarial, read-only). Date: 2026-09-26.
Repo state: a clean worktree of `d231276` on `feature/new` (`/tmp/claude-1000/r2/wt`, removed at the end). The main tree had uncommitted edits by other agents, so nothing here describes them.
Scratch and evidence: `/tmp/claude-1000/r2/` (mutation files `mut/`, probe scripts `scratch/`, Lean probe bodies `lean/`, the test-mutation plugin `tmut/r2patch.py`). This is `/tmp` evidence, the same weakness the docs review below flags in the design docs (R2-D-16). Every probe is described here well enough to rerun.

Baselines I reproduced at `d231276`:

| gate | command | result |
|---|---|---|
| full lint, no cache | `lint_records.py --jobs 2` with an empty `TRACE_LINT_CACHE` | `SUMMARY PASS`, 849 admissible (245 Python, 604 Lean), 212 beside exemplars, 47 controls, 0 violations. 1365 Lean jobs, 1365 run on the 3070, 0 from cache |
| self-test | `lint_records.py --self-test --jobs 2` | `SELF-TEST PASS (v2 rules): 72 fixture blocks + host-down`, exit 0 |
| emitter tests, no Lean | `pytest tests/tool_records` | 37 passed, 2 skipped |
| emitter tests, Lean | `TOOLREC_LEAN=1 pytest tests/tool_records` | 39 passed, 0 skipped, 34.5 s |

## 1. Verdict

Not yet fit to generate training data. It is much closer than at REVIEW-1.

What got better, measured: the uniqueness theorem `u` now catches REVIEW-1's ML2 (a hole in a non-pinning position). Controls are derived and checked through `u`, and ML3 and ML4 fail. Host-down fails loudly and caches nothing. The Python half rejects every REVIEW-1 Python mutation. 295 held-out Python records that the emitter admitted from seeds 2001-2400 pass the linter with 0 violations.

What is still wrong falls in four groups:

1. **The Lean gate still has ways to pass a proof that proves nothing about the instance.** `u` is checked at the lane's declared `hole-type`, not at the type the statement elaborates. A statement that Lean also proves at `43/2` passed as "pinned" (B-2). A verdict proved from contradictory hypotheses passes when the hypotheses are named `_` or are two defining equations (B-3). A verdict label whose statement is `False` passes. The §5.3 sentence "This is what makes a Lean pass imply a right guess" is false today.
2. **A tool-channel filter teaches a false rule.** 32.11's `degenerate:` predicate reads the answer. In the tool channel "parallel columns ⇒ no" now holds on 100% of admitted draws. In the DSL channel it is false on 35% of parallel draws (B-1). Every single record is correct. The orchestrator's claim that filters make "only shortcuts, never wrong targets" holds per record. The claim fails as a safety argument, because the shortcut is a false theorem.
3. **The grader and the emitter have holes.** 24.10's `read:` drops the second capture, so the tool check never sees part of the answer (B-4). The comparator accepts `2+3` and `(1,476)` as integers, lets `ZeroDivisionError` escape, and hangs on `9^9^9`. The Python sandbox reads host files, writes outside its directory, and leaves processes alive after the timeout. The linter runs every Python body, even one that failed the static checks, with no sandbox. The emitter cannot emit about 88 lane keys (multi-signature blocks). It draws questions through a different spinner than training, and they differ on 91% of 2.3 and 3.3 seeds.
4. **The test suite does not guard the gates.** 6 of 12 non-Lean test mutations survive: the collision gate, the predicates, the stderr check, the generator digest, Lean warnings, and the minus rule can all be disabled with the suite green. The one 3070 test also passes with `u` replaced by `True`.

Before the files become data: (1) derive `u`'s binder type from the elaborated hole, or reject a hole under a cast (B-2). (2) Make the non-vacuity check syntactic-name-blind, and require every verdict statement to contain a slot (B-3). (3) Ban `a` in predicates, or apply them to both channels at the sampler (B-1). (4) Fix 24.10's `read:` and add a lint that every capture reaches the template (B-4). (5) Sandbox the linter's Python run and put pyexec in a mount namespace. (6) Add the missing test cases listed in §5.

## 2. Findings

Counts: 4 BLOCKER, 21 MAJOR, 14 MINOR.

Severity: BLOCKER = a wrong, non-unique or unverified training target can pass, or a false rule is taught. MAJOR = a gate that can be bypassed, a pipeline that cannot run its own corpus, or a systematic learnability trap. MINOR = local or cosmetic.

| id | severity | where | finding | evidence | proposed fix |
|---|---|---|---|---|---|
| B-1 | BLOCKER | `band-32-linear-algebra/linear-algebra-1-decision-lanes.md:977`; STYLE §6.4 l.712-716; `lanes.py:411` (`compile_predicate` allows `a`) | 32.11's `degenerate:` starts `search('^yes', a) and …`. It removes every "parallel columns, target in the span" draw from the tool channel only. The REVIEW-1 B-2 fix made each record unique and made the channel teach a false rule. | Seeds 1-2000 (`scratch/shortcut_3211.py`, `shortcut.out`). DSL channel: parallel-no 982, parallel-yes 526, independent-yes 492. Tool channel after the predicate: parallel-no 982, parallel-yes **0**, independent-yes 492. "Parallel ⇒ no" is 100% in the tool channel and wrong on 526/1508 = 35% of parallel draws in the DSL channel. Mutation P10 (`a == 'no' and n[-1] % 4 == 2` on 8.1) also passes and makes m ≡ 2 (mod 4) 40/40 "yes" in the tool channel against 40 yes / 38 no in the DSL channel. | Predicates may read `q` and `n` only (drop `a` from `compile_predicate`). A draw that is degenerate for the tool channel is redrawn at the sampler for both channels, or the lane gets a canonical certificate (for example the certificate with the first free coefficient 0), so no draw is dropped. Add a lint: per lane, compare the joint distribution of (question features, answer) before and after the predicates. |
| B-2 | BLOCKER | `lanes.py` `uniqueness_theorem`; `emit.py:206-207`; lint L57 | `u` quantifies the hole at the lane's `hole-type`, not at the type the statement gives the hole. A hole under a cast, `(?1 : ℝ)`, is proved unique over ℕ, while the record's statement holds at other reals. This is REVIEW-1 B-1 again through a different door. | Mutation M14 (`mut/mutL_weaku.md`): `hole-type: ℕ`, statement `(121 + 5 : ℝ) / 6 + 0 < 22 ∧ (22 : ℝ) ≤ (121 + 11) / 6`. Lint: `lean 1/1`, 0 violations. Kernel check of the same statement at `43/2` on the 3070 (`lean/m14_4321.lean`): `'t' depends on axioms: [propext, Classical.choice, Quot.sound]`, no error. The statement also does not say "minimum", which no rule detects. | Build `u` from the elaborated type of the hole (ask Lean with `#check` on the filled statement, or forbid a slot inside a type ascription). Add M14 to the fixture. |
| B-3 | BLOCKER | `lint_records.py:1730-1745` (`needs_witness`); L56; STYLE §5.3 | The non-vacuity check can be bypassed. (a) Hypotheses named `_` are not seen as hypotheses. (b) Two "defining" hypotheses `x = e1`, `x = e2` are both treated as safe, but together they are contradictory. (c) A verdict label whose statement is `False`, with `refute: … => exact id`, passes; the exclusivity check is then empty. In all three cases the Lean proof does not depend on the instance. | `mut/mutL_underscore.md`: `(_ : x < 0) (_ : 0 < x)` then `omega`: `lean 1/1`, 0 violations. `mut/mutL_vacuous.md`: `(h1 : x = 99 * 1) (h2 : x = 0 * 1)`, proof `exact absurd (h1.symm.trans h2) (by norm_num)`: `lean 2/2`, 0 violations. `mut/mutL_falselabel.md`: `verdict: no solution => theorem t : False`: `lean 2/2`, 0 violations. The proofs in (a) and (b) close by contradiction, so the same body proves the opposite label (inferred from the proof shape; the guess check against the DSL answer is the only thing that keeps the label right). | Treat every binder with a `Prop` type as a hypothesis, whatever its name. Treat a data binder with two or more defining equations as a hypothesis. Require each verdict template to contain at least one slot (a question number). Add a check that `t` does not also prove the other label's statement (run the record's proof against the other label: it must fail). |
| B-4 | BLOCKER | 24.10 lane `read: 3+$0+x+$1 => $0` (band 24); also 9.7 `unit_short_boundary`, 26.12, 26.14 (beside); `comparator.py:181-208` | The `read:` pattern captures `$1` and the template drops it. The part of the answer in `$1` is never compared with the tool output. A tool pass does not verify those answer tokens. | With the project comparator: `read_guess("3+4+x+banana", "expr", "3+$0+x+$1 => $0")` returns `4`, so `3+4+x+999`, `3+4+x+banana` and the true answer compare equal (`scratch/cmp_edge.py`). Found by faithfulness reader C (D4). | Lint: every `$k` in the pattern appears in the template. Rewrite 24.10's `read:` so that the full answer is compared. |
| M-1 | MAJOR | `emit.py:51`, `:146`; `lane_spec.py` `surfaces()` | The emitter raises `stale_binding` for any value or claim block that lists more than one `signature:` template, because it counts one surface. About 88 lane keys cannot be emitted at all. | Faithfulness reader C (D3), confirmed by reading `emit.lean_body`: `alternative {alt} but the lane has {len(templates)}`. | Index surfaces the same way the linter does (§8.4.1 item e). Add a test with a two-template value lane. |
| M-2 | MAJOR | `configs/tool_channels/bindings.lock.json`; `binding.py` | The lock binds only bands 2-16. 500 keys bound (322 by exemplar, 166 unique, 12 by tie-break), 286 unbound. 36 "unique" keys rest on fewer than 8 draws. Band-32 Python lanes cannot be emitted. | Counts from reading the lock file. | Bind the full corpus. Require a minimum draw count for "unique" (at least 30), else fall back to an exemplar. |
| M-3 | MAJOR | `tool_records/draw.py:69`; `datasets/shard_manager.py:599` | The emitter and the linter spin with `create_spinner(seed).spin_problem`. Training spins with `spin_problem_deterministic(problem, seed=…)`. The same seed gives a different question. L12 ("the live spun question") therefore checks against a path training does not use. | `scratch/spincmp.py`, 100 seeds per stage over 11 stages: 918 same, 182 different. 2.3: 91 of 100 differ (`Calculate $18 × 82$?` against `Find $18 × 82$?`). 3.3: 91 of 100 differ. 13.1, 15.1, 16.9, 24.1, 32.4, 6.5.4, 65.3, 8.1, 8.3: 100 of 100 same. | Call one spin function from all three places. Add a test that the tool question equals the shard question for a sample of seeds per stage. |
| M-4 | MAJOR | `draw.py:62-65` (`generator_digest`) | The digest hashes only the generator's own module. An edit to a helper module (a bank, `trace_notation.py`, a shared base class in another file) changes the output without changing the digest. The lock stays "fresh". | Code read. Test mutation `no_gen_digest` (digest check disabled) leaves the suite green (§5). | Hash the draw output of a fixed seed set per stage, not the source. |
| M-5 | MAJOR | `lint_records.py:860-866` (`run_python`) | The linter runs every Python body on the host with no sandbox, even one that already failed the static import rule. | `mut/mut_nt8.md` record at line 1152: `import os; print(os.system('touch /tmp/claude-1000/r2/PWNED_BY_LINT') + 994)`. The lint fails it with L22, and the file `/tmp/claude-1000/r2/PWNED_BY_LINT` exists after the run (rerun 18:19). | Skip execution when a static rule fails. Run bodies through `pyexec` (with the fixes in M-6). |
| M-6 | MAJOR | `tool_records/pyexec.py` | The sandbox isolates the network only. A body can read host files, write outside its directory, and start a process that outlives the timeout. `random` gives different output per run. A body that kills its zygote kills the replacement too, and `ExecutorError` aborts the whole admission job. | Probes: read `/etc/hostname` and the home directory; wrote `/tmp/claude-1000/r2/PWNED_PYEXEC`; a background process wrote `/tmp/claude-1000/r2/PWNED_LATE` after the timeout. Network isolation held. | `bwrap` with a read-only root, a private `/tmp`, `--die-with-parent`, a PID namespace, and a new process group killed on timeout. Seed or forbid `random`. Treat a dead executor as a per-record reject. Before the RL stack runs model programs through it, this is a BLOCKER. |
| M-7 | MAJOR | `comparator.py:154-270` | The comparator evaluates the guess. An unevaluated expression equals its value: `2+3`, `10/2`, `5.0` read as the int 5; `18 × 82` equals 1476; `(1,476)` reads as 1476. `5%0` raises `ZeroDivisionError`, which is not `ValueError_`. `9^9^9` hangs (timeout at 5 s in my probe). | `scratch/cmp_edge.py`. Correct: `1,234` = 1234, `[1,234]` is a two-element vector, `{1,234}` is not `{1234}`, U+2212 and en dash fold, `Yes` ≠ `yes`. | For `int`, accept only a numeral string after folding. Catch every exception as a reject. Cap exponent size before `**`. Never reuse `same()` as an RL answer grader without these, or `final_answer_exactness` pays for copying the question. |
| M-8 | MAJOR | L77 (`module_partition_findings`) | Files that declare `stages:` without `module:` escape the partition check. A stage can be dropped from a band with 0 violations. | Mutation L77 (`mut/l77/`, the three band-32 files with 32.12 removed): `lean 68/68, python 20/20`, 0 violations. | Make the partition per band from the curriculum registry, not from a `module:` field. |
| M-9 | MAJOR | L30/L31 grounding; `lanes.py` slot matching | Grounding is a value-set check. A `#k` slot on a yes/no lane accepts the numbers in any order, so a program that swaps two givens passes when the swapped program prints the same label. | Mutation P6 (8.1 `converse_residue` seed 5, target and modulus swapped): passes, 0 violations. | On lanes whose output is a label, use positional `#qN` slots. Or run the program on a second draw with the givens permuted and require a different result. |
| M-10 | MAJOR | `lint_records.py` L58 | L58 grounds a claim guess by "appears in the question or the body". A dead `have` in the body grounds any number. | Mutation M24 (`mut/mutL_claim.md`): 13.1 claim `∃ x : ℝ, 0 < x ∧ x + 121 / x ≤ 121`, body with `have h1 : (22 : ℝ) ≤ 22 := le_refl _`, guess 22 for "find the minimum": `lean 1/1`, 0 violations. The statement says nothing about 22. | Ground a claim guess in the statement only. Lint unused `have` lines. |
| M-11 | MAJOR | `lint_records.py:1255-1288` (`Cache`); `DEFAULT_CACHE` = `/tmp/claude-1000/trace-lint-cache` | Cache entries carry no integrity check, and the default directory is a shared `/tmp` path that every agent writes. A forged JSON entry turns a failing body into a pass. | `scratch/poison.sh`: run 1 of `mut/mutL_cache.md` fails (L50 `unsolved goals`, L57 `sorryAx`). I rewrote the two cached failures to `rc: 0`. Run 2: `lean: 2 bodies, 0 to run, 2 cached`, `lean 1/1`, 0 violations. | Store an HMAC over (salt, body, result) with a key outside `/tmp`, or store only passes signed by the remote host. Use a per-user cache directory with mode 0700. |
| M-12 | MAJOR | `admission.py:315-328` (`collision_gate`) | The gate keys on (stage, question) inside one run. It sees neither a collision across stages nor across runs. | `scratch/leakscan.py`, seeds 1-400 over all lanes: 34,817 questions, 959 shared across stages, 0 with different answers. The largest groups are byte duplicates (16.11/23.1: 214; 16.16/23.11: 92; 16.17/23.6: 87; 16.12/23.4: 81). | Key the gate on the question only, over the manifest of all runs. Decide whether 23.x wrappers emit at all (see m-7). |
| M-13 | MAJOR | `tests/tool_records` | 6 of 12 non-Lean test mutations survive, and the one 3070 test does not exercise `u`. | §5, table T. | Add the tests listed there. |
| M-14 | MAJOR | STYLE §6.4 l.712-716; L66 | There is no floor on the fraction of draws a predicate admits. A predicate that rejects 90 of 97 draws passes when the note states the count. | Mutation P9b (`mut/mut_nt8_pred_all_noted.md`): 0 violations. Without the count, L66 catches it. | Fail when fewer than half the draws survive unless a maintainer ruling is cited. |
| M-15 | MAJOR | 9.4 `equal_segment_boundary`, 9.6 `equal_base_boundary` | The answer copies a given in every draw, and the lanes are not classified as copies (claim-echo). | Leak scan: answer in question 47/47, 3 distinct answers, modal 0.38 and 0.36. Reader A (M1). | Classify as claim-echo under open ruling Q-1, or `beside`. |
| M-16 | MAJOR | 14 claim-echo lanes, 40 records (open ruling Q-1) | The guess restates the question. A 10-15× answer weight lands on a copy. | Reader C (D1). Leak scan: 9.2 (4 lanes), 9.3, 9.7 (3 lanes), 24.6, 24.7, 26.1, 26.3 have the answer in the question on 100% of admitted draws. Not every flag is a defect; 26.1 is a substring false-positive class in CLAUDE.md. | Get the Q-1 ruling before emission. Hand-check each 100% lane. |
| M-17 | MAJOR | 23.10 `obstruct`; 24.4; 27.5 and 27.15 | Guessable answers. 23.10: when the question says "mod 4" the answer is 3, modal 0.66. 24.4: the guess is the question's k with a constant prefix. 27.5/27.15: "concyclic" iff the points form an axis rectangle at the origin, readable from coordinates. | Reader B (D9), reader C (D2, D5), leak scan. | Widen the instance space; sibling generators. |
| M-18 | MAJOR | 23.8 `positive_gate`, `integrality_gate`, `minimality_contradiction`; 16.12/23.4 `noncoprime_product_gate` | The question does not name the asked quantity (23.8 asks for "the other root" without saying so; 16.12 never names phi, tau or sigma, and the gcd gate the question asks for is not in the statement). | Reader B (D4, D5). | Fix the question templates (source defects; file in the repair queue). |
| M-19 | MAJOR | 15.8 `tree_colorings`, `perfect_matchings`; 15.9 `rook_forbidden_diagonal` | Arithmetic shadow: the Lean statement is the DSL's formula, not a statement about trees, colourings or matchings. `perfect_matchings` uses truncating ℕ division that is right only because v is even. 15.9 states one concept in two shapes inside one stage. STYLE Appendix A.2 allows this today. | Reader B (D1-D3). | maintainer ruling: shadow statements in bands ≤ 30 are `beside` or get a real statement. |
| M-20 | MAJOR | STYLE §6.1 l.650-664; bands 31-84 | M-9 (a `none` lane sharing a question template with a `record` lane) is scoped to bands 9-30. No rule covers 31-84, where a measured leak is live: 66.1 `segment_off_line` at 36%. | Docs reviewer R2-D-1 (BLOCKER there; I rate it MAJOR because the lane pair is not emitted yet: M-2). Reader C (D6: 66.1, 66.2, 65.6, 66.6, 66.4). | Extend §6.1 to every band. |
| M-21 | MAJOR | 16.16/23.11 `parity_reject`, `mod3_reject` | The wording names the verdict, which STYLE §6.2 forbids, and the lanes are `record`. | Docs reviewer R2-D-5; reader B (D6: one question group, two statement shapes). | Make them `none` or reword the siblings. |
| m-1 | MINOR | L52; lean budget | The slowest body is 9912 ms against a 10 s budget (15.1 `named_people_not_adjacent`, seed 142, `strategy.md:715`). One `t + u` job took 10235 ms. `u` jobs have no budget. | Full no-cache run timings: median 504 ms, p99 4.2 s. | Budget `u` jobs too; shrink the 15.1 instance or proof. |
| m-2 | MINOR | L30/L31 | 542 (record, question number) pairs are grounded only because a lane constant has the same value (mostly exponents 2, 0, 1). | `scratch/constground.py`. | Ground a number only by a slot, never by a constant. |
| m-3 | MINOR | STYLE §6.4 | Still says the admission code "is not written yet". It is (`src/olympiad_data/tool_records/`). | Text read. | Update. |
| m-4 | MINOR | STYLE §8.4.2 | Says `@k` is "an operator the question writes". The linter does not check that. | Code read (`lanes.py`). | Check it, or drop the sentence. |
| m-5 | MINOR | STYLE §5.3; `test_lean_batch.py:62-66` | "This is what makes a Lean pass imply a right guess" is repeated in the test docstring. The test passes with `u` replaced by `theorem u : True := trivial`, so `t` alone rejects its wrong guesses. | Test mutation `no_u_real`: only a static string test fails; the 3070 test passes. | Add a 3070 test whose wrong guess satisfies `t` and fails only `u`. |
| m-6 | MINOR | L53 | Reads only DSL answers. §8.4.1 table labels that no record uses are never proved. | Code read. | Prove every label once per lane. |
| m-7 | MINOR | 23.x records | Byte-identical duplicates of 16.x records (wrapper stages). | Reader B; leak scan (m-12 counts). | Emit once, or give the wrappers their own instances. |
| m-8 | MINOR | 15.8 `perfect_matchings` | ℕ division is correct only because v is even. | Reader B (D2). | State `2 ∣ v` or use ℚ. |
| m-9 | MINOR | 16.15 `zero_construct` | The ℕ domain is an added given; over ℤ the construction is not unique. | Reader B (D7). | Say ℕ in the question. |
| m-10 | MINOR | 23.12 `crt_then_euler` | The CRT conjunct is a constant string and does not bear on the asked residue. | Reader B (D8). | Drop it or vary the system. |
| m-11 | MINOR | 23.10 `factor_3mod4_obstruct` | The question calls a 3-mod-4 prime a "Fermat prime". | Reader B (D10). | Fix the wording. |
| m-12 | MINOR | 16.11/23.1 `fermat_prime` | The gate `Nat.Prime p` is not Fermat's legality condition (`p ∤ b` is missing). No wrong target today because the generator filters `base % p != 0`. | Reader B (D11). | Add `¬ p ∣ b`. |
| m-13 | MINOR | 2.3 question bank | `Calculate $18 × 82$?` and `Find $23 * 48$?`: an imperative with a question mark. | `spincmp.py` output. | Known bank issue (CLAUDE.md "query banks are not position-aware"); file in the repair queue. |
| m-14 | MINOR | `lanes.py:385` | `_ALLOWED_CALLS` regex raises `FutureWarning: Possible nested set` on every run. | Every lint log. | Escape the `[`. |

The design-doc review (six docs: NONE-LANES-1, M9-COST-V2, DIVERSITY-1, QUESTIONS-71-84, P1-PYTHON-GEOMETRY, GEOMETRY-VARIANTS-1, against STYLE) found 1 BLOCKER, 15 MAJOR, 18 MINOR. M-20 and M-21 above are two of them. The others that bear on data:

| id | severity | finding |
|---|---|---|
| R2-D-3 | MAJOR | STYLE says `degenerate:` predicates carry no answer information and lets them read `a` (this is B-1's mechanism). |
| R2-D-4 | MAJOR | STYLE names 32.11 as a Lean `value verdict` block; the family file keeps Python with a reason STYLE rejects ("no single Lean hole type"). |
| R2-D-6 | MAJOR | 16.17/23.6 `zero_reject` sibling needs two proof texts for ⊤ and finite values, which breaks "one proof text per lane". |
| R2-D-8 | MAJOR | GEOMETRY-VARIANTS-1's `#k` includes per-record proof constants; its G7r and G10 `u` proofs cannot be written in the slot language. |
| R2-D-9 | MAJOR | G6, G7, G7r, G9 put holes outside §5.4's closed position list. |
| R2-D-10 | MAJOR | GEO designs omit question-validity conditions (collinear points, vertical bisector, C = A). |
| R2-D-11 | MAJOR | GEO proposes answer-vs-given `degenerate:` predicates: B-1's mechanism again. |
| R2-D-12 | MAJOR | M9-COST's option-A probe cannot reach its stated power (about 18 blocked 66.1 instances in 400 seeds, not 400). |
| R2-D-13 | MAJOR | 80.2/80.3 and others: same surface, different stage, different answer. The template group is per substage, so nothing catches it. (My leak scan found 0 such cases in the linted bands; 71-84 records are not in the corpus yet.) |
| R2-D-14 | MAJOR | Verdict lanes commit the answer as the first differing token (`∃` / `¬ ∃`) before any derivation. Needs a ruling. |
| R2-D-15 | MAJOR | DIVERSITY lever H7 ("too large to enumerate") makes the proof depend on instance size, which §5.5 forbids. |
| R2-D-16 | MAJOR | Every number in the six docs rests on `/tmp` scratch; predictions are not committed. |
| R2-D-2, D-7 | MAJOR | STYLE §6.1 postdates and ignores M9-COST; P1's correctness claim is for a different, longer proof text. |

The 18 MINOR doc findings (count mismatches, stale cross-references, one unchecked zero-angle case) are in `/tmp/claude-1000/r2/scratch/docs_review.md`.

## 3. Linter mutations

26 mutations: 15 caught, 1 caught with a side effect (the body still ran), 10 missed. The brief's class "a control or refute that fails for the wrong reason" is rows 7 and 8.

| # | class | mutation | result |
|---|---|---|---|
| 1 | MP1 (REVIEW-1) | 2.10.3 `print(890606 + 1)` | caught: L30 (967, 921 not in program), L32 |
| 2 | MP2 | operands swapped | caught: L32 (positional `#q1 * #q2`) |
| 3 | MP3 | different method, `sum(… for _ in range(…))` | caught: L32 |
| 4 | MP4 | `sympy.nsimplify(sympy.Float(…))` | caught: L26 |
| 5 | ML1 (ported to 13.1) | tautology statement, question numbers dropped | caught: L31 (0, 121), L32 |
| 6 | ML2 | non-pinning hole | caught: L57 (`u` does not kernel-check) |
| 7 | ML3 | control edits the given, not the hole | caught: L61 |
| 8 | ML4 | control with `1.5` in ℕ | caught: L63 (does not elaborate), L64 |
| 9 | ML5 | beside note cites `§8 B-99` | caught: L14 |
| 10 | ML6 | beside claim, guess 42 | caught: L58 |
| 11 | ML7 | coverage row cites `§8 B-99` | caught: L78 |
| 12 | wrong phrase position | 8.1 phrase forced to the suffix on a prefix seed | caught: L12 |
| 13 | predicate rejects nearly everything | 90/97 rejected, no count in the note | caught: L66 |
| 14 | host down | `OLYMPIAD_LEAN_HOST=nobody@host.invalid`, fresh cache | caught: L51 on all 7 bodies, 0 cache files written |
| 15 | forbidden import | `import os; os.system('touch …')` | caught: L22, L29, L30, L32, **but the body ran** (M-5) |
| 16 | answer literal | the same record: answer 994 as a literal | caught: L29 |
| 17 | wrong-position slot, yes/no lane | 8.1 `converse_residue` seed 5, target and modulus swapped | **missed** (M-9) |
| 18 | predicate rejects nearly everything, noted | as 13, with the count in the note | **missed** (M-14) |
| 19 | answer-conditioned predicate | `a == 'no' and n[-1] % 4 == 2` on 8.1 | **missed**; makes a 40/40 shortcut (B-1) |
| 20 | L77 bypass | 32.12 dropped from band 32 | **missed** (M-8) |
| 21 | weak `u` | `hole-type: ℕ`, hole under `(… : ℝ)` | **missed**; 43/2 kernel-checks (B-2) |
| 22 | vacuous verdict, two defining hypotheses | `(h1 : x = 99 * 1) (h2 : x = 0 * 1)` | **missed** (B-3) |
| 23 | vacuous verdict, `_` hypotheses | `(_ : x < 0) (_ : 0 < x)`, `omega` | **missed** (B-3) |
| 24 | vacuous label `False` | `verdict: no solution => theorem t : False`, `refute: … => exact id` | **missed** (B-3) |
| 25 | claim grounded by a dead `have` | 13.1 claim, guess 22 | **missed** (M-10) |
| 26 | cache poisoning | forged `rc: 0` for two failing bodies | **missed** (M-11) |

Not rerun: REVIEW-1 MP5 (a beside record with a changed question). Beside records are no longer admissible (§6.3), so the mutation no longer tests a data path.

## 4. Lean faithfulness and the no-cache rerun

**Kernel.** The full lint with an empty cache ran all 1365 Lean jobs (604 record bodies with their `u`, refutations, witnesses and controls) on the 3070 at `--jobs 2`. Every job ran; none came from the cache; all passed. Import floor 3136 ms. Kernel time: median 504 ms, p99 4.2 s, max 9912 ms (m-1). This covers far more than the required 60 bodies.

**Reading.** Three readers read 624 records closely (174, 153 and 297), each against its question and its generator. Result: every guess equals the value its question asks, and every value statement pins its hole at the declared type. The problems they found are the source and learnability items in §2: M-15 to M-19, m-7 to m-12, and B-4. Reader A (bands 2-9) found no BLOCKER. Reader B (bands 13-23) found the arithmetic-shadow group, rated BLOCKER under the brief and MAJOR here because STYLE Appendix A.2 allows it pending a ruling. Reader C (bands 24-84) found B-4 and the emitter's multi-signature failure (M-1).

**Probes run by hand on the 3070.**

| probe | body | result |
|---|---|---|
| M14 at 43/2 | `lean/m14_4321.lean` | proves; the weak-`u` statement does not pin (B-2) |
| `exact id : False` | `lean/m15a_false.lean` | fails (`?m.2 → ?m.2` is not `False`, `sorryAx`). So a `False` label cannot be proved, but it can be refuted by any value record, which is why mutation 24 passes |

## 5. Emitter attacks

| attack | result |
|---|---|
| held-out admission, seeds 2001-2400, bands 2-8, 9 lanes | 1373 draws: 1150 admitted, 105 `degenerate_instance`, 118 `template_excluded`, 0 collisions, 0 over 512. Exemplars: 0 match, 0 mismatch, 33 out of range (no exemplar seed is in 2001-2400, so this run compares nothing byte-for-byte) |
| admitted bodies against the exemplar templates | 295 admitted records (up to 40 per lane, 9 lanes, all Python) relinted as sampler records: `python 295/295`, 0 violations. Each matches its lane template (L32) and every static rule |
| wrong binding | the lock selects by exemplar where one exists; 12 keys by tie-break; `ties_any_order` mutation is caught by 1 test |
| stale lane | `lane_digest` is checked; `generator_digest` is module-only (M-4) |
| multi-signature lanes | `stale_binding` for about 88 keys (M-1) |
| sandbox escape | host read, host write, late process: all succeed; network blocked (M-6) |
| nondeterminism | `random` output differs per run in pyexec (M-6); `PYTHONHASHSEED=0` is set |
| comparator | thousands commas, list commas, U+2212, en dash: correct. Expressions, tuples in `int`, `5%0`, `9^9^9`: wrong (M-7). Dropped capture: B-4 |
| spin path | 182/1100 questions differ from the training path (M-3) |
| collisions | per stage and per run only (M-12) |

**Test suite, table T.** I broke one piece of `tool_records` at a time with a pytest plugin (`tmut/r2patch.py`) and ran `pytest tests/tool_records`.

| mutation | suite result |
|---|---|
| `same()` always True | 3 failed (caught) |
| `sorryAx`, `ofReduceBool` allowed | 1 failed (caught) |
| no network isolation | 1 failed (caught) |
| tie-break with 1 draw | 1 failed (caught) |
| ungrounded check off | 1 failed (caught) |
| exemplars ignored | 1 failed (caught) |
| collision gate off | **37 passed** |
| predicates off | **37 passed** |
| stderr check off | **37 passed** |
| generator digest ignored | **37 passed** |
| Lean warnings accepted | **37 passed** |
| minus rule ASCII | **37 passed** |
| `u` replaced by `True` (with `TOOLREC_LEAN=1`) | 1 failed (a static string test); the 3070 test passes |
| exclusivity refutations dropped (with `TOOLREC_LEAN=1`) | 2 failed (static string tests); the 3070 test passes |

## 6. Contract checks

| check | method | result |
|---|---|---|
| same question → different answer | all lanes, seeds 1-400, keyed on the exact question | 0 |
| same question → different trace shape | same, keyed on (question, lane template) | 0 different templates across 959 cross-stage shared questions |
| instance-level leaks | answer-in-question rate and modal share per lane | flags listed in M-15 to M-17; not all hand-checked |
| predicate shortcuts | channel distributions before and after predicates | 32.11 live (B-1); P10 constructed |
| orchestrator claim: "filters create only shortcuts, never wrong targets" | as above | True per record. As a safety argument it fails: B-1's shortcut is a false rule that a model applying it gets wrong on 35% of parallel draws |

## 7. What I did not check

- Lean admission on held-out seeds. Only 16.9 has an interim proof, and I did not run it. The held-out comparison covers Python lanes only.
- Byte-for-byte exemplar comparison on held-out seeds: no exemplar seed falls in 2001-2400. I relied on the template match instead.
- Whether the arithmetic-shadow and claim-echo lanes should exist. These wait on maintainer rulings (Q-1, Appendix A.2).
- The 18 MINOR design-doc findings beyond the summary line.
- Every leak-scan flag by hand. CLAUDE.md shows flags that are deliberate or false positives; M-16 needs that pass.
- The wrong-label proofs in B-3 (a) and (b) as separate kernel runs. I inferred them from the proof shape.
- Bands 71-84 siblings and the band-09-11 geometry siblings, which are not in `d231276`.
- The RL reward routes in `src/olympiad_data/rl/`. M-7 says what breaks if the comparator is reused there; I did not check whether it is.
- Load and throughput of admission beyond the one held-out run (1373 draws).
