# Agent Note: every numeric equality a trace prints is true, and a gate keeps it so

Status: implemented

## Problem

The Q-DSL audit of 2026-11-06 (`ignored/spec03/audit/q-dsl/report.md`, W1)
recomputed every `=` chain of 37,560 drawn rows with exact fractions. Nine
classes of false lines trained in certified stages. Certification checks the
answer, so none of them failed a gate:

| class | stages | before |
|---|---|---|
| floor quotient written as division | 30 stages of bands 2 and 4 (33 use the digit line) | `$22 ÷ 7 = 3$` |
| false relation restated, then its truth value | 2.20-2.23, 2.26 | `$25 > 73$`, `$= 0$` |
| Newton quotient as a middle term | 77.4, 77.8, 77.11, 77.15 | `x₁=2−(−11)/4=−11/4=19/4` |
| count and probability in one chain | 31.15 | `\|Aᶜ\|=6−2=4/6 → P(Aᶜ)=2/3` |
| fraction divisor or base without brackets | 71.7, 71.17, 74.1, 74.11, 77.2, 77.9, 80.14 (9.5, 9.6 bracketed too) | `1/27/16`, `B=2/2/3`, `2/3^4=16/81` |
| rounding written with `=` | 5.9.3, 6.21.2, 6.22.2 | `$10000.05 = 10,000$` |
| garbled reduce | 3.13.1-3.13.4 | `$\gcd(5, 5) = 5$ = 1` |
| a contradiction written as an equation | 7.6 | `m = 0 → 0 = 99 → ∅` |
| a sum in Z_d written as an integer sum | 38.13, 40.4 | `f(1)+f(2)=1+2=0` |

6.16.2 (D-56) also dropped a valid second solution: branch 2 was solved only
when its root was an integer, so `5y − 5 = 19` (y = 24/5 ≥ 2) never appeared.

## Decision

Each class is repaired at the renderer that emits it, so the literal reading of
the line is true. The procedure lines that make bands 2-4 good stay; only the
false form changes.

- Long division writes the digit as a floor: `$⌊22 ÷ 7⌋ = 3$`. One helper,
  `core/symbol_spin.py::long_division_digit_line`, replaces three copies.
- Integer comparison (2.20-2.26) shows the true relation, digit by digit as
  4.9 does, then evaluates the asked relation with an Iverson bracket:
  `$25$ vs $73$`, `$2 < 7$`, `$25 < 73$`, `$[25 > 73] = 0$`. Negatives compare
  magnitudes and flip, or decide by sign (`$−7,729 < 0 < 7,502$`).
- Newton: `x₁=2−(−11)/4=2−(−11/4)=19/4`.
- 31.15: `|A|=2, |Ω|=6 → P(A)=2/6=1/3`, `|Aᶜ|=6−2=4 → P(Aᶜ)=4/6=2/3`.
- A fractional or negative divisor or power base carries brackets
  (`trace_notation.paren_divisor`, `strategy_common.fmt_divisor`, and the
  local `_wrap`/`_par` helpers).
- A rounded value is `≈`, an exact one `=`, decided by exact comparison
  (`modeling_scale._rel`). A quotient that does not terminate is written to
  sig + 3 significant digits and `…`, never as a 40-digit cut-off.
- 3.13: `$\gcd(8, 10) = 2$ → 4/5`, the arrow the band already uses to reduce.
- 7.6: `m = 0 → 0x = 99 → ∅`. 38.13/40.4: `1+2=3≡0 mod 3`.
- 6.16.2 solves both branches exactly every time; the answer is the full
  solution set (`y = −6 or y = 24/5`). A draw that hides a valid branch would
  instead teach "the second branch always fails", a shortcut the model would
  learn in place of the check.

`scripts/audit_numeric_equality.py` is the checker (a port of the auditor's
`inline_check.py` with a real parser), and
`tests/generators/test_trace_numeric_equality.py` draws every scheduled stage
through the training path and fails on any false equality.

## Alternatives considered

- Hold the defective stages (audit W1 option B). It does not work for the
  core bands 2 and 4, and it leaves the defect in the generator.
- Floor digit as `22 = 7·3 + 1`. True, but it states the remainder before the
  line that computes it: the magic jump `_exact_division_digit_steps` was
  rewritten to remove (2026-08-12).
- Always `≈` on rounding lines. Simpler to predict, but `(1.5)^2 ≈ 2.25` hides
  an exact value; the exact-or-approximate rule is fixed by the shown numbers.
- 6.16.2: draw instances with one solution only. Rejected (see above).
- Normalise the answer span's minus glyph in the formatter (audit W6 option B).
  Not done here: 1,483 rows in 109 stages, three owners, and oracles that
  compare answer strings exactly. The plan is in the W-DSLA hand-off.

## Consequences

- The checker reads `/` as a fraction bar that binds tighter than `÷`
  (`1/2 ÷ 4/15` is `(1/2)÷(4/15)`, band 3's notation), a chain of bars left to
  right, `^` as XOR on a propositional line (34.1), and skips `≈`, `≡`, `mod`
  lines and pieces with letters or `[ ]`. A line written outside that reading
  needs brackets.
- The default test draws seeds 0-9 of every generator of the 1,255 scheduled
  stages (about 7 s). `OLYMPIAD_FULL_EQUALITY=1 pytest -m slow` draws 0-199.
- Over seeds 1-400 of every generator of every scheduled stage, 63 stages change
  traces, no question changes, certification is identical (522,790 pass, 1,210
  fail before and after), and only 6.16.2 changes answers (90 draws, each now the
  full solution set; checked against an independent solver).
- 6.16.2 answers change on draws with two solutions; 6.21.2 answers keep the
  4-significant-figure chain, now written with `≈`.
