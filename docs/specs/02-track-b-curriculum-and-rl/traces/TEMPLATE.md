# Trace family: <family name>

Status: standardized to [STYLE.md](../STYLE.md) v2 (<yyyy-mm-dd>); `lint_records.py <this file>` prints `SUMMARY PASS`.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: <agent name>. Date: <yyyy-mm-dd>.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record,
program and proof in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`; a file is
done only when that command prints `SUMMARY PASS`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|

State every substage of the module that you assign to a *different* family, and why.

Coverage (STYLE.md §8.3): one row per lane (`problem_type`) seen in seeds 1-400,
status `record`, `beside` (the old stage keeps no tool variant; the corrected
sibling's record is in §5) or `none` (reason required, with evidence when the
reason is "Lean cannot state it"). A note cites §8 requirements by id
(`§8 B-2`), names admission predicates (`degenerate:`, `excluded:`), and says
`over 512: <why no shorter faithful form exists>` when the lane's largest
record is over 512 tokens.

````text
```coverage
module: <generator source path fragment>
stages: <only when the module is split over files, or wider than the family>
stage | lane | tool | status | note
```
````

## 2. Tool

`python` or `lean` per lane, and why under STYLE.md §6.1 (bands 0-8 Python,
9-30 Lean with no Python fallback, 31-84 Lean when the lane passes the probe).

## 3. Current DSL record

Two or three real records, verbatim, from
`./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`,
with the token counts it prints, in ```text blocks. Do not hand-edit them.

## 4. Instance and IR

- Facts and relations in `olympiad.ir.2` terms (Spec 02 §6.3): `name := expr`.
- `answer_type` and the comparator `type` of STYLE.md §7.
- Where the values live in the generator today (file:line), and what the
  generator must expose to emit this IR. This is the migration note.

## 5. Tool records

For every lane with records, one ` ```lane ` block (STYLE.md §8.4) above the
lane's first record: `type:` (and `read:`), the `bind:` lines, the program
template (Python) or the signature templates, `proof:` lines, hole types and
uniqueness proof (Lean value), or the verdict table (Lean verdict), plus
`refute:`, `witness:`, `wording:`, `degenerate:` and `exclude:` where the lane
needs them. Every record below it is the block's fill (STYLE.md §8.4.5, L83):
change the block, then re-render the records. The `record` lanes of one template group
share one block (`lane: a b`, STYLE.md §5.3), and a group that draws values and
labels is one `kind: value verdict` block. `lane_bootstrap.py` drafts them;
read every line.

Then fenced `record` blocks rendered by `scripts/trace_design/make_record.py`
from real draws (STYLE.md §8.1): at least one per `record` lane, one beside
record per `beside` lane (a design exemplar, not admissible data, STYLE.md
§6.3), and for a lane whose size varies, the record with the largest token
count over the lane's draws in seeds 1-400 (STYLE.md §9). `control` blocks are
optional regression tests for value records (STYLE.md §5.4).

No ```python or ```lean block appears outside records and controls (L80).

## 6. Contract check

Why the question fixes the trace shape: which program or proof, which names,
which order. List every choice the generator makes that the question does not
disclose. A hidden choice is a non-unique target and goes to §8.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. A family
does not choose or exclude phrases; a phrase that is wrong for a family is a
defect of the bank and goes to STYLE.md.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each defect in the current generator output is
stated here as a requirement the corrected sibling stage must meet, with its
evidence, and marked **blocks** (the lane's coverage status is `beside` or
`none`) or **does not block** (the lane stays `record`). One table, first
column the id (`B-1`, `B-2`, ...); notes and beside records cite these ids and
the linter checks that they exist (L14, L78).

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

Only conventions this family needs that STYLE.md does not already fix, one line
each: the choice, the reason, the alternative rejected. A convention that other
families will also face is proposed for STYLE.md, not decided here.

## 10. Open questions for the maintainer

## 11. Not verified

What this design has not checked. The linter does not check the review-only
rules of STYLE.md §10; say which of them this file relies on.
