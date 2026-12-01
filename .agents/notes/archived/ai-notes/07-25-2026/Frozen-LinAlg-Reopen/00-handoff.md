# Handoff: reopening the frozen linear-algebra strand at 32.8

**Date:** 2026-07-25. **Written before a context compaction.**

## THE DECISION (the maintainer, this session)

Training will **backtrack to stage 32.8 and re-run forward from there.**
Consequently **every stage >= 32.8 is now OPEN for fixing.** The old
"frontier freeze at 36.9" no longer governs anything at or above 32.8.

This supersedes the freeze language in the root `CLAUDE.md`.

Note the freeze was already broken independently: **32.2, 32.4, 32.5, 32.7,
33.5 and 33.10 had their generators rewritten on Jul 24** (commits `63270e7`,
`0c14a2f`, `389f6c5`), after the run had passed them.

## WHY THIS STARTED

The maintainer pulled a live 37.5 sample off the run:

    eval: Cov[0][1]=Σ(x−x̄)(y−ȳ)/3=-16/3
    rw:   Cov=[[8/3,−16/3],[−16/3,146/9]]

`146/9` is Cov[1][1]. **No line derives it.** The captured generation failure
showed the model stalling on the SIGN of a mean, because no line derived a mean
either. His words: "these matrix multiplications have too much magic stepping."

**His original complaint about 32.4 is already fixed in source** -- 32.4 at HEAD
emits one dot product per output entry. The magic stepping he saw is in the
TRAINED data. For 32.4/32.7 the lever is regenerating shards, not editing again.

## THE WORK QUEUE FOR 32.8+ (from the frozen-LA audit, worst-first)

Audit evidence is in the session transcript; these are its rankings, with the
orchestrator's independently reproduced numbers where noted.

| stage | defect | extra lines | affordable |
|---|---|---|---|
| **32.8 Matrix Inverses** | 4 answer entries, 2 sign flips, 4 divisions, up to 4 reductions in ONE `rw:` line. `check:` touches 1 of 4 entries, so a wrong `A⁻¹[1][1]` always passes. detector 33%, strict 42%. | +5 | 9 |
| **33.6 Diagonalization** | two full matrix products (8 mults, 4 adds) shown as four bare vectors; `det(P)` never computed. strict 84%. Strictly worse than the 33.5/33.10 defect `389f6c5` fixed. | +5 | 9 |
| **33.4 Eigenvalues** | roots appear by factorisation fiat on 100% of draws: `(λ−−2)(λ−6)=0` with no discriminant. Its Vieta `check:` is GOOD -- keep it, it is the model for the others. | +3 | 14 |
| **33.13 / 33.14** | same fiat. 33.14 also ASSERTS `det=1/2` with no `a·d−b·c` anywhere. 33.13's check is half-ceremony (trace of a correlation matrix is always 2). | +2 / +3 | 12 / 13 |
| **33.8 Gram-Schmidt** | whole projection-and-subtraction in one `=`; `u1·u1=26` asserted while sibling 33.7 computes the same quantity. **strict_grounding passes it at 0%** -- the case proving the gate is necessary but not sufficient. | +3 | 10 |
| 32.9 Rank/Nullity | pivots asserted, `check: rank+nullity=3` is a tautology (nullity was DEFINED as 3−rank). 3 answers total. | +2 | 19 |
| 33.3 Change of Basis | `c1=(−4·7−−8·11)/20=3` -- exactly the Cramer pattern `63270e7` split for 32.5, not swept. | +2 | — |
| 33.7 Projections | fuses reduction + two scalar mults; `check:` constant across 200 draws. Prerequisite for 33.8. | +2 | 12 |
| 32.12 / 33.12 Assembly | ~60% of every trace is a constant string; 33.12's `lemma: L_eig tr=4,det=−12→λ=−2,6` hides trace, det AND both eigenvalues behind one arrow. | +3 each | — |
| 33.9 Least Squares | `rw: x̂=25/26=25/26` performs nothing. Cosmetic but teaches that `rw:` can be a no-op. | +1 | — |
| 33.2 Basis/Dimension | `rw: rank=1` never derived; `check: dim=rank` restates a definition. | +1 | — |

**Token budget is NOT a constraint in this band** -- max observed 379 (32.7)
against 512. The binding limit is `Trace(max_lines=...)`, default 10, ceiling
40. Precedent for raising it with a documented reason: 32.5 (11), 32.7 (13),
37.5/37.7 (12), 33.15 (11).

### Already done this session (do not redo)
- **32.11 Span Membership** and **33.15 Normalized Eigenvectors** -- commit
  `527276a`. 32.11 was a coin flip on 77% of draws; 33.15 printed
  `‖v‖²=4²+−3²=25`, false as written, on 226/600 draws.

### Still CLEAN at HEAD -- leave alone
32.3, 32.4, 32.7, 32.10, 33.5, 33.10.

### Documented-narrow, not broken
33.13 (15 possible matrices by construction), 33.14 (21 answers), and the
binary-verdict stages 32.11/33.2/33.5/33.6.

## KNOWN SIGN-FUSION IN THIS BAND (not yet fixed)

`_par`/`_sgn` helpers were added to `generators/linear_algebra.py` and applied
ONLY to 32.11 and 33.15. The same fusion remains in **32.4** (`4·6+−8·0`),
**32.7** (`c2=−−8·14`), **33.4** (`λ²−4λ+−12`, `(λ−−2)`). Apply the helpers
when touching those stages.

Also: **32.5 has a 97% ascii-minus glyph split** on its `given:` line --
`surface = f"{a}x+{b}y={e}"` with raw ints at `linear_algebra.py:213` and `:245`,
producing `-6x+-5y=-1` one line before `det=[−6·−1−−5·−5]`. Two f-strings. It
changes question text, so it is a data change.

## TWO STRUCTURAL HOLES IN THE GATE (`trace_dsl.strict_grounding`)

Both found by agents this session. Fix in the gate, not by exempting stages.

1. **Verdict-blind.** 32.11 scores 0% before AND after its fix, because the
   answer is a word carrying no numeric literal. Needs a different question:
   *does any line compute a quantity whose value differs between the outcomes?*
   Affects 32.11, 33.2, 33.5, 33.6 and every yes/no stage in the corpus.
2. **Logarithm-blind.** `_produces` needs a side whose literals are all known
   carrying an arithmetic glyph, and skips any side containing the new value as
   "the result side" -- so an exponent being solved for can never appear on a
   qualifying side. Found at 69.5.

Also **necessary but not sufficient**: 33.8 hides five operations in one line
and passes at 0%.

## CERTIFICATION IS NOT A CORRECTNESS GATE ON 155 STAGES

`is_computational_certification_stage` routes bands **6, 7, 8, 63-70** to a
shape-only verifier. Domain oracles are skipped, `numeric_answer` is None, so
the only surviving check compares `answer` to `symbolic_answer` -- two fields
the generator sets from the same string.

**Demonstrated:** a 65.3 problem answering `x=99999` certifies at
`C1_answer_oracle`.

Bands 32/33 do NOT have this problem -- their oracle recomputes from
`cert_payload` independently. But 32/33 certification is still silent on
whether the TRACE derives the answer: 120/120 accepted on every stage the audit
flagged. Same shape as the 58-62 / 71-84 headline defect: **certified correct
and unlearnable at the same time.**

## METHOD THAT WORKED (keep doing this)

- **The saturation gate**: distinct questions at 40 vs 600 draws, AND >= 20
  distinct answers. The growth half alone is too weak -- band 63 grew fine while
  collapsing onto 4-11 answers.
- **Mutation-test every new test.** Restore the defect; the test must fail.
  This caught two of my own tests that asserted internals rather than behaviour.
- **Verify agent claims, do not relay them.** An agent reported 66.1 as
  "genuinely narrow, only 3 verdicts mathematically possible". FALSE -- two of
  its draws were constructed so the negative outcome was unreachable. The
  orchestrator had already passed that claim to the maintainer. It is now 34 answers.
- **`scripts/audit_magic_steps.py`** locates two defects (uncomputed value,
  ascii-minus). Known false positives: a value whose debut is the `given:` line,
  and symbol-carrying reductions (`A=165π/180=11π/12`). It locates; it does not
  convict.

## COMMITS THIS SESSION

`0e6ec0c` band 37 + un-vacuum the DSL gate; `aa4d0a3` 80.5 negative
probabilities; `cfb67cf` trace_dsl literal extractor; `527276a` 32.11 + 33.15;
`3ccce41` 52-54 / 64.7-64.12 / 65-66 / 78.8; `845770e` 69.x/70.x;
`a78cdd7` 63.x / 64.1-64.6.

Full suite at `a78cdd7`: **3262 passed, 3 failed** -- the 3 are
`tests/vocab/test_runtime_vocab_resolver.py`, PRE-EXISTING (confirmed by
stashing), v3 vocab map never covered bands 63/64.

## OPEN, NOT STARTED

- Corpus-wide ASCII-minus sweep: **136 of 788 stages** at >=50% of samples.
- Wave B: new capability substages (elimination/exhaustion, counterexample/
  witness, pigeonhole/extremal, induction).
- v3 vocab map extension for bands 63/64.
- `language/banks/queries.py` position-blindness (CONVERT_QUERY / FIND_QUERY
  read ungrammatically mid-clause) -- affects any generator using those slots.
