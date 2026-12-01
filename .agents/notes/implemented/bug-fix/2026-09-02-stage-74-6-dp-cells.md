# Agent Note: Stage 74.6 renders the edit-distance table one cell at a time

Status: implemented

## Problem

Stage 74.6 (edit distance, "DP States and Boundaries") and the lcs lane of
74.7 printed each DP row as a bare vector:

```
eval: D1=[1,0,1,2]
eval: D2=[2,1,0,1]
eval: D3=[3,2,1,1]
eval: D[3,3]=1+min(0,1,1)=1
```

Every cell of that vector was one output token hiding the whole recurrence
step: pull the i-th character out of a BPE token (`cba` and `cbb` are single
StarCoder2 tokens; `caab` is `ca`+`ab`), pull the j-th out of the other,
compare, branch, look up three neighbours, take the min, add one. The final
line restated the last cell after the row had already printed it, so it was a
copy, not a derivation.

On the live d512 run (2026-09-02 holdout probe) every 74.6 failure landed on
the first computed cell D[1,1], which is purely "does s_1 equal t_1". Across
two samples with different strings the model put P('1')=0.566/0.569 and
P('0')=0.433/0.430. Identical distributions for different inputs is the class
prior for that cell, not a computation: the derivation was not conditioned on
the question. Downstream the model's tables were mostly self-consistent, so
the recurrence had been learned and the character comparison had not.

## Decision

`verified_goal_steps_c1._string_dp_cells` renders the table as:

```
rw: D[i,0]=i, D[0,j]=j; s_i=t_j ⇒ D[i,j]=D[i−1,j−1]; s_i≠t_j ⇒ D[i,j]=1+min(D[i−1,j−1],D[i−1,j],D[i,j−1])
eval: s=[b,c,d], t=[a,d]
eval: D0=[0,1,2]
eval: D1=[1; b≠a→0+1=1, b≠d→1+1=2]
eval: D2=[2; c≠a→1+1=2, c≠d→1+1=2]
eval: D3=[3; d≠a→2+1=3, d=d→2]
```

The strings are spelled one character per token before any cell. Row 0 is
printed. Each row opens with its boundary cell, then one term per cell in
computation order: the two characters at (i, j), the verdict, and the value.
An edit mismatch shows the min the recurrence read and then the increment
(`0+1=1`); a match shows the diagonal copy. The lcs lane shows `max(up,left)`
with both operands, and `diag+1` on a match. The restated final line is gone;
the last term of the last row is the answer.

The instance shrank to fit the 512-token ceiling. Lengths were 2-6 over
`abc` (edit) and 3-6 over `ab` (lcs); they are now 2-5 with a cap of 16
computed cells (edit) and 12 (lcs), as `EDIT_*` / `LCS_*` constants in
`verified_goal_breadth_c2.py`. The edit alphabet grew to `abcd` because the
smaller instance concentrated the answer: at (2,5)/16 the modal share over
300 draws was 0.42 on `ab`, 0.38 on `abc`, 0.32 on `abcd` (the old instance
sat at 0.34).

Measured through the real spin+format path (`scripts/audit_token_budget.py`,
3000 draws): 74.6 worst 502, 74.7 worst 464, zero over. 74.6 sits at the
ceiling the way 80.8 does. Pins in `test_steps_c1._OVER_BUDGET` updated;
both stages registered in `test_token_budget_repair.REPAIRED`.

## Alternatives considered

- **Full operands on every edit cell** (`c≠b→1+min(1,2,0)=1`, 18 tokens).
  First version. A 4x4 table went to 585 tokens; at the old lengths, 903.
  Fitting it meant 3x3 tables at most, which collapses the answer onto
  {0,1,2,3}. The three min operands are all restated values (two on the
  previous line, one the preceding term), so per the 39.11 rule they were the
  first thing to drop. The min result and the increment stay.
- **Operand-free cells** (`c≠b→2`, 7 tokens) with the old 2-6 lengths.
  Rejected: a 6x6 table still overruns (~570), and it fuses the three-way
  lookup, min and increment back into one token.
- **Keep the row vectors and add only the spelled-out strings.** Rejected:
  the comparison verdict is the bit the model was flipping a coin on, and it
  would still be hidden inside each cell token.
- **Shorten the 94-token `rw:` line** (`⇒` is three tokens, `−` two).
  Rejected for now: it is the corpus-wide notation contract, and the saving
  (~18 tokens) does not change which instances fit.
- **Cap at 15 cells to gain headroom by excluding 4x4.** Rejected: the
  largest square is the natural worst case to keep, and 502/512 over 3000
  draws is under, not over.

## Consequences

- `tests/generators/test_stage74_6_dp_cells.py` pins the shape (chars line,
  row 0, |s| rows of |t| terms), checks every term's characters against
  their positions and its verdict/operands/value against the recurrence,
  compares the answer with an independent recursive edit distance / lcs,
  asserts the instance stays inside the cell cap while still drawing 4x4 and
  the 2x5/5x2 extremes, and asserts edit's modal answer share stays under
  0.40 with at least 6 distinct values.
- 74.6 answers now range 0-5 instead of 0-6; lcs 0-4.
- The 74.6 and 74.7 data distributions change for any run that has not
  passed them. The live schedule closed at band 84 on 2026-07-31, so this is
  a next-run change.
- The `grid_paths` lane of 74.7 still prints its rows as bare vectors. Its
  cells are sums of two visible neighbours with no character lookup, so it
  does not have the defect that motivated this change, but it is the same
  fused-cell shape. Not addressed here.
- Not verified: convergence on the new trace. The claim rests on the probe's
  input-independent probabilities, not on a wandb measurement of the new
  stage.
