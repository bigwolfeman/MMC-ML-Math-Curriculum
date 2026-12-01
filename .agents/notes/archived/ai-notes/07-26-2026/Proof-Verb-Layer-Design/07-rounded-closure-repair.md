# Rounded-Closure Leak/Collapse Repair — 41.1 42.5 46.1 46.2 46.6 47.1 48.1 51.1 51.3 52.4 53.2 56.1 56.4 56.6

Agent: RoundedClosureFix. Scope: 14 stages flagged by the corpus-wide 34+
leak/collapse scan, dispatched as "file A" (`rounded_closure.py`).

## Scope correction (found before any fix)

All 14 stages route through `rounded_closure.py`'s `_bandc.build(stage, rng)`,
which returns non-`None` for every one of them. The matching per-stage
branches inside `rounded_closure.py` itself (e.g. `_build_fe_data`'s
`stage == "46.1"` etc.) are **dead code** for these 14 — unreachable, since
`_bandc.build()` always wins when it returns non-`None`. The real
`q_core/surface/answer/data/steps_fn` for all 14 live in
`src/olympiad_data/generators/rounded_closure_bandc.py`'s `_b_41_1.._b_56_6`
functions. Editing only `rounded_closure.py` would have been theater (the
code there never executes). Logged to vlt (`proof-verb-design/19`) before
proceeding. Verified no concurrent agent in this dispatch claims
`rounded_closure_bandc.py`; repo was clean at the time. `rounded_closure.py`
itself was **not modified** — nothing in it needed to change.

## Classification (repro: `bc.build(stage, rng)` + norm-substring test, then
manual read of each `_b_*` function + 2000-draw structural measurement)

| Stage | Class | Evidence |
|---|---|---|
| 41.1 | FALSE POSITIVE | `f⁻¹(k)` is an index 0..n-1 into a printed permutation array — necessarily a substring of the array's own digits (26.1 pattern), real search required. |
| 42.5 | FALSE POSITIVE (already hardened) | Code comment at the site: previously `max(vals)` scored 100% via a "biggest number" shortcut; already rewritten to "least value ≥ average" so the witness requires computing the average. Witness is drawn from the enumerated set (unavoidable substring, same as 26.1). |
| 46.1 | FALSE POSITIVE | `f(g(x))` composition value is one of `f`'s own printed codomain digits — real 2-hop lookup required. |
| 46.2 | FALSE POSITIVE (already hardened) | Code comment: answer is a pure function of `n`'s parity and the oracle (`certification/oracles/rounded_closure.py`) hardcodes that closed form from `n` alone, so widening to a general involution is out of scope; generator already forces a fair coin over parity so neither `fixed=0/1` is a skewed majority. `modal=52%` is the documented floor, not a defect. |
| 46.6 | FALSE POSITIVE | cycle length of a permutation — small int coincidentally present among the array's own digits; genuine cycle-trace required. |
| 47.1 | FALSE POSITIVE | `f(x)=cx mod m`; answer is `c·k mod m`, small-modulus coincidence with already-printed `c`/`k`/`m`, real modular multiplication required. |
| 48.1 | FALSE POSITIVE | count of points on a circle (0-4); count coincides with small already-printed digits (radius²/coords) but requires computing each point's `d²` and comparing to `r²`. |
| 51.1 | FALSE POSITIVE | CRT solution; `uniq=35/60` (very high diversity). The "none" hits are the fixed boilerplate phrase "...or none." in `q_core`, present in every rendering regardless of branch — zero differential signal, not a leak. |
| 51.3 (+.1-.4) | FALSE POSITIVE | Vieta's second root `r2 = S − r1`; small answer coincidentally present among the coefficients, real subtraction/division required. |
| 52.4 | CLAIM-ECHO (already hardened) | `q_core` names all 3 outcomes ("continuous, removable, or jump") — vocabulary disclosure, not answer leak (present unconditionally). Code comment: was 0.4/0.3/0.3 skewed (constant-answer ~50-62%), already rebalanced to ~1/3 each outcome-first. |
| 53.2 | CLAIM-ECHO (already hardened) | Same pattern ("independent, disjoint, or dependent") + already deliberately balanced sampling across the 3 branches (~30/33/37% observed). |
| **56.1** | **REAL LEAK — FIXED** | See below. |
| **56.4** | **REAL LEAK — FIXED** | See below. |
| 56.6 | FALSE POSITIVE + CLAIM-ECHO combo | "irreducible" named in `q_core` (CLAIM-ECHO); numeric roots are small-int coincidences (FALSE POSITIVE). Distribution already ~62.5% roots / 37.5% irreducible (computed by hand from the `p∈{2,3,5,7}` case enumeration), `modal=30% uniq=8` — healthy. |

## The two real bugs (`rounded_closure_bandc.py`)

### 56.1 — Orbit-Stabilizer II
Orbit size `d = m/gcd(k,m)` equals the printed modulus `m` (`"X=Z_m"`)
**verbatim** whenever `k` is coprime to `m`. For **prime** `m` (3, 5, 7 were
in the original `randint(3,8)` range) *every* nonzero `k` is coprime, so
`d == m` was forced on every single draw for those `m`. Measured (2000
draws, saved pre-fix copy of the file): **`P(d==m) = 77.5%`**, plus
`P(n==d)` (i.e. the `t==1` branch prints `"G=Z_n"` as the same value again)
= 23.4%.

Fix: restrict `m` to composite values (`{4,6,8,9,10,12}`) so a proper
divisor of `m` is always reachable (mirrors the existing 56.3 fix's own
reasoning — "prime Z_p has only trivial quotients... restrict to composite
orders"); bias `k` toward realizing a proper-divisor orbit size 85% of the
time (`d==m` survives as a ≤15% edge); bias `t` away from 1 the same way.
Post-fix (2000 draws): **`P(d==m) = 13.6%`, `P(n==d) = 14.7%`** — both at
the file's own established ≤15% edge-case convention. No change needed to
the certification oracle (`_rc_aa_orbit_stabilizer` already brute-force
simulates the orbit from `n,m,k,p` independently — data-schema unchanged).

### 56.4 — Ideals/Quotient Rings II
`a·b mod d`; whenever `a==1` or `b==1` (identity multiplier) the product is
an **exact verbatim copy** of the other printed operand. Measured pre-fix:
**`P(a or b ∈ {0,1}) = 43.8%`**. The file already had an 85/15 bias
excluding `0` (documented: "min_number scored ~50%") but did not exclude 1,
which causes the identical failure mode one level up.

Fix: extend the existing bias to also exclude `1` from the 85%-majority
lane (`nontrivial = [x for x in range(d) if x not in (0, 1)]`), same 85/15
split, falls back to the full range (documented edge, `d=3` naturally has
only one nontrivial residue so the pair repeats more often but is never a
verbatim copy: `2·2 mod 3 = 1 ≠ 2`). Post-fix: **`P(a or b ∈ {0,1}) =
9.75%`**. No oracle change needed (`_rc_aa_quotient_ring` recomputes
`(a*b)%d` independently from the cert payload).

## Verification

1. **Leak/modal/uniq, before → after** (60 draws, `norm(answer) in
   norm(question)`):
   - 56.1: `leak 88%→67%` (residual is small-int coincidence with `k`/`p`,
     same false-positive class as the other 12 stages — confirmed by
     inspecting the surviving hits), `modal 22%→38%`, `uniq 7→8`.
   - 56.4: `leak 67%→43%` (now under 50%), `modal 32%→30%`, `uniq 9→8`.
   - All other 12 stages unchanged (not touched): leak numbers match the
     brief's repro exactly.
2. **Trace-shape determinism**:
   `scripts/audit_trace_shape.py --stages 41.1 42.5 46.1 46.2 46.6 47.1
   48.1 51.1 51.3 52.4 53.2 56.1 56.4 56.6 --draws 400` → `EXIT 0`, 14/14
   stages Tier-1 testable, 0 violations.
3. **Token budget**: `scripts/audit_token_budget.py` (100 draws/stage) →
   `OVER CEILING: 0`; longest stage 211 tokens (51.1), all comfortably
   under 512 (56.1 max 192 after widening `m` to 12, still healthy
   headroom).
4. **Shallow-shortcut scan** (400 draws, one-step expressions over raw
   `data` fields + max/min/sum/first/last/count of printed integers):
   best hit rate across all 14 stages is **46.1 at 40%**; 56.1 = 21%, 56.4
   = 18%. All under the 50% bar. Script:
   `/tmp/.../scratchpad/shallow_scan.py` (scratchpad, not committed).
5. **Certification**: `build_certification_report(..., policy=
   "olympiad_certified", use_z3=False)` over 300 seeds/stage, all 14 →
   `not_accepted=0, below_c2=0`.
6. **Oracle independence / mutation test**: tampered `answer` (+1 or
   "WRONG") on a real 56.1/56.4 problem → oracle correctly returns
   `accepted=False` for both (oracle recomputes from `cert_payload`, does
   not trust `problem.answer`).
7. **Fix-reverted comparison** (the mutate/confirm/revert this task asks
   for, done via a saved pre-edit copy of the file rather than a new
   pytest test, since no new automated test was added): re-measured the
   two structural rates against `git show HEAD:...rounded_closure_bandc.py`
   — confirms the "before" numbers above (77.5%/23.4% and 43.8%) came from
   the actual original code, not an invented baseline.
8. **Full suite**: `PYTHONPATH=src ./.venv/bin/python -m pytest tests/ -q`
   → **3464 passed, 6 skipped, 1 xfailed, 2 xpassed, 4 failed**. 3 of the 4
   failures are the declared pre-existing `tests/vocab/
   test_runtime_vocab_resolver.py` failures. The 4th
   (`test_shortcut_38_47.py::test_binary_oracle_locked_stages_are_a_fair_
   coin_not_a_skewed_one`, failing on stage `39.14`) is **not mine**: `git
   status` shows `abstract_algebra/groups.py`, `rings.py`, and
   `test_shortcut_38_47.py` itself are concurrently modified in the shared
   working tree by another dispatch group (group C, owns 38.2-39.14) —
   confirmed `39.14` does not appear anywhere in `rounded_closure.py` or
   `rounded_closure_bandc.py`, and the failing test file is mid-edit by
   someone else right now, not by me.
   Targeted reruns: `tests/generators/test_stage41_57_rounded_closure.py`
   → 26/26 passed.

## Not verified / honest gaps

- No NEW pytest test was added for 56.1/56.4 (fixed the existing generator
  logic; the existing `test_stage41_57_rounded_closure.py` suite already
  covers determinism/certification generically and passed). The
  mutate-confirm-revert was done by comparison against the saved original
  file rather than a fresh test asserting the specific rate bound — a real
  regression test (`assert P(d==m) <= 0.20` style) was not added to the
  repo; if a future edit reintroduces the prime-modulus path nothing will
  catch it automatically.
- Did not attempt to remove the small "point={p}" field in 56.1's question,
  which is printed but never used in the derivation (the orbit size is
  point-independent for this translation action) — out of scope (not a
  leak/collapse defect, just an unused surface variable) and left alone.
- Did not re-audit whether other stages in `rounded_closure_bandc.py`
  outside my 14 (e.g. 56.3's own documented fix) have residual issues —
  out of assigned scope.
