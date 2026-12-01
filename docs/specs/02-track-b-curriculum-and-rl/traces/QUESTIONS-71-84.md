# Question grounding in bands 71-84 (verified_goal_breadth)

Status: measurement, read-only. Agent M71, 2026-09-26, branch `feature/new` at `71a871c`.

Question: G9 found that no band-71 question asks for the quantity its answer
gives (verified-goal-71.md §8 B-10). Do bands 72-84 have the same defect?

Answer: yes. 104 of 121 stages have no template that asks for the answer or
names it by a closed term. One stage (79.7) asks. 16 stages give a closed term
whose value is the answer but never ask for it (class TERM, below; it needs a
ruling). Over 48,400 draws, 0.8% ask, 13.0% are TERM, and 86.2% ask nothing
or ask for something else.

## 1. Why the result is structural

Every question in bands 71-84 comes from `verified_goal._question`
(`verified_goal.py:924`). It fills one of 12 frame sentences with the stage
title, a flavor word, a view word and the builder's `surface` string. No
builder in `verified_goal_breadth*.py` overrides the question. Training draws
only case `standard`, so the four edge frames never occur.

Measured over all 48,400 draws: every question uses one of the 12 frames, each
at 8.2-8.5% of draws. None of the 12 frames names a quantity. One frame
("Compute the certified result from ...") contains a compute verb; the other
11 say "validate", "audit", "close", "resolve", "give the certified answer" and
so on. The stage titles are noun phrases. So the only text that can ask for
anything is `surface`, which each builder writes as a data string.

Consequence: no new question frame can come from the old stages. Old stages
are never edited (R1), so every lane that needs a request needs a sibling
stage.

## 2. Method

1. For each of the 121 substages 71.1-84.10, I generated seeds 1-400 at
   difficulty 1.0 through the training path (registry generator, then
   `create_spinner(seed).spin_problem`). The spinner does not change these
   questions (0 of 48,400 differ from `question_template`). I decoded
   `cert_payload` for `surface` and the check ops. Scratch:
   `/tmp/claude-1000/m71/` (`dump.py`, `dump.jsonl`, `stats.py`, `hand.py`,
   `summarize.py`).
2. Each stage has one `problem_type` in training (the registry name), so a
   "lane" in the per-stage table is the stage, and a "sub-lane" is the answer
   shape (answer with numbers masked). Stages with more than one sub-lane are
   split where the class differs (74.7, 78.1, 81.2).
3. I wrote the classification rules (§3) to a file before I read any dump,
   applied them mechanically, then hand-checked every stage from its surface
   templates and at least 3 full records per band.

## 3. Classification rules

Written before the run (`/tmp/claude-1000/m71/RULES.md`):

- The frame, flavor, view and title words never count as a request.
- R1, request cue: in `surface`, a `?`, a request word (find, compute,
  determine, decide, evaluate, solve, count, how many, which, whether, what,
  give, return, state, classify, least, smallest, largest, max, min, optimal),
  or a key named goal, find, query, ask, target, want, need, unknown.
- **ASKS**: an R1 cue names the answer quantity (the answer's label, or the
  verdict alternatives).
- **MISLEADING**: an R1 cue names a different quantity than the answer gives.
- **LABEL-ONLY**: no R1 cue, but the answer's label or quantity name is a data
  label in `surface` (`even_limit=` for answer `L=`).
- **GENERIC**: none of the above.

Added after I read the data (so it is not a pre-registered class):

- **TERM**: `surface` is a closed term, a definition or a one-unknown equation
  whose value is the answer, so the question has one target although it asks
  for nothing. Examples: `H(1/8,1/8,1/8,1/8,1/2)` → `H=2`;
  `round_half_up(17.14175, dp=0)` → `17`; `kx=mg: 5*x = 3/2*10` → `x=3`;
  `w=(1+1i)z+(1-1i), z=0+0i` → `w=1-1i`. TERM is between ASKS and GENERIC.
  REVIEW-1 M-12 ruled that 71.10 (`sum 1/(n(n+1)), N=139` → `S_139=139/140`)
  does not ask. Under that ruling every TERM stage is `beside`. This needs a
  Maintainer ruling (§7).

Derivable (hand judgement per stage or sub-lane): **Y** the question holds
all the data and the answer quantity has one natural reading once named;
**P** the data is present but a hidden convention picks the target (which
vertex, which of two computed values, a tie-break, a coefficient order);
**N** the question lacks data the answer needs.

## 4. Per-band results

| band | stages | stages with an ASKS template | stages with a TERM template | stages with neither | draws ASKS | draws TERM | draws LABEL-ONLY | draws GENERIC | draws MISLEADING | draws derivable Y / P / N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 71 | 10 | 0 | 1 | 9 | 0 | 400 | 1200 | 2400 | 0 | 3200 / 0 / 800 |
| 72 | 10 | 0 | 1 | 9 | 0 | 400 | 0 | 3600 | 0 | 2400 / 1600 / 0 |
| 73 | 8 | 0 | 5 | 3 | 0 | 2000 | 400 | 800 | 0 | 2800 / 400 / 0 |
| 74 | 10 | 0 | 0 | 10 | 0 | 0 | 894 | 3106 | 0 | 2291 / 1709 / 0 |
| 75 | 8 | 0 | 0 | 8 | 0 | 0 | 0 | 2800 | 400 | 2400 / 800 / 0 |
| 76 | 8 | 0 | 0 | 8 | 0 | 0 | 400 | 2800 | 0 | 2800 / 400 / 0 |
| 77 | 8 | 0 | 4 | 4 | 0 | 1600 | 400 | 1200 | 0 | 3200 / 0 / 0 |
| 78 | 9 | 0 | 1 | 8 | 0 | 290 | 800 | 2400 | 110 | 3200 / 0 / 400 |
| 79 | 8 | 1 | 2 | 5 | 400 | 800 | 0 | 2000 | 0 | 3200 / 0 / 0 |
| 80 | 8 | 0 | 0 | 8 | 0 | 0 | 1200 | 2000 | 0 | 2000 / 1200 / 0 |
| 81 | 8 | 0 | 0 | 8 | 0 | 0 | 0 | 3200 | 0 | 3007 / 0 / 193 |
| 82 | 8 | 0 | 1 | 7 | 0 | 400 | 0 | 2800 | 0 | 3200 / 0 / 0 |
| 83 | 8 | 0 | 1 | 7 | 0 | 400 | 0 | 2800 | 0 | 2400 / 800 / 0 |
| 84 | 10 | 0 | 0 | 10 | 0 | 0 | 400 | 3600 | 0 | 3200 / 400 / 400 |
| all | 121 | 1 | 16 | 104 | 400 | 6290 | 5694 | 35506 | 510 | 39298 / 7309 / 1793 |
Draw share over all 121 stages: ASKS 0.8%, TERM 13.0%, LABEL-ONLY 11.8%,
GENERIC 73.4%, MISLEADING 1.1%. Bands 72-84 alone (111 stages, 44,400 draws):
1 ASKS stage (0.9% of draws), 15 TERM stages (13.3%), 95 stages with neither.

Lanes that are entirely GENERIC, LABEL-ONLY or MISLEADING: 104 stages (all
their draws). Stages with at least one ASKS template: 1 (79.7). Stages with
at least one TERM template: 16 (71.10, 72.9, 73.1, 73.4, 73.5, 73.7, 73.8,
77.1, 77.5, 77.6, 77.7, 78.1 without its KL sub-lane, 79.4, 79.5, 82.4,
83.3).

## 5. Hand check and disagreements

The mechanical pass found no R1 cue that is a request in any stage. Its only
hits are data labels: `target=` in 74.7 (coin target) and `target 0` in 84.5.
So the mechanical result is 0 ASKS, 0 MISLEADING, 13 LABEL-ONLY, 108 GENERIC.
I hand-checked all 121 stages (surface templates of every stage, full
records of 74.4, 74.10, 81.2, 84.10, 83.8, 76.7, 78.2, 75.2, 84.3, 74.3,
72.1, 72.10, 73.3, 80.1, 83.4, 79.6, 78.6, 77.2). The hand pass disagrees on
25 stages:

| kind | stages | reason |
|---|---|---|
| mechanical GENERIC, hand ASKS | 79.7 | `predict r=2` is a request; "predict" is not in the R1 word list. The quantity is I, the column name of `(r,I)=[...]`. |
| mechanical GENERIC, hand MISLEADING | 75.7 | `resolve pivot=x1: C1 with C2` asks for the resolvent; the answer is its width. |
| mechanical GENERIC, hand MISLEADING (sub-lane) | 78.1 KL | `KL(p‖q), p=..., q=...` denotes a number; the answer is `KL=finite` or `KL=infinite`. |
| mechanical GENERIC or LABEL-ONLY, hand TERM | 71.10, 72.9, 73.1, 73.4, 73.5, 73.7, 73.8, 77.1, 77.5, 77.6, 77.7, 78.1 (H, Hpq), 79.4, 79.5, 82.4, 83.3 | TERM did not exist in the pre-registered rules. |
| mechanical GENERIC, hand LABEL-ONLY | 71.4, 71.6, 74.1, 76.6, 77.4, 84.1 | the label stem differs from the answer label (`even_limit` vs `L`, `n=5` vs `x5`, `x0` vs `x1`, `BFS_layers` vs `layers`). |
| mechanical LABEL-ONLY, hand split | 74.7 | only the `lcs s=,t=` sub-lane is label-only; coin, knapsack and grid sub-lanes are GENERIC. |

The hand check agrees with G9 on band 71 except 71.10, which I class TERM
(G9 and REVIEW-1 M-12: not asked). It is the same object, named differently;
§7 asks for the ruling.

## 6. Per-stage table

Columns: hand class (with sub-lane draw counts when split), mechanical class,
distinct answers, modal share, raw answer string in the question, all answer
values in the question after label stripping (`w=3-2i` → `3-2i`; each comma
field), derivable, sibling fix pattern (§8), note. Seeds 1-400, difficulty
1.0. Value-in-question counts for small integers and bits are mostly
coincidence (75.5, 75.8, 74.2, 84.1); the raw hits in 72.8 and 81.1 are the
title word ("Continuous", "Metric"), and in 75.1 the `accept=` data label.

| stage | hand | mech | distinct | modal | raw in q | values in q | derivable | fix | note |
|---|---|---|---:|---:|---:|---:|---|---|---|
| 71.1 | GENERIC | GENERIC | 2 | 52% | 0 | 0 | N | NEW | no sequence defined (G9 B-1) |
| 71.2 | GENERIC | GENERIC | 142 | 3% | 0 | 18 | Y | VAL | least N never stated (G9 B-2) |
| 71.3 | GENERIC | GENERIC | 162 | 3% | 0 | 0 | Y | VAL | least N (B-2) |
| 71.4 | LABEL-ONLY | GENERIC | 112 | 2% | 0 | 0 | Y | VV | even_limit=/odd_limit= are data labels (B-13) |
| 71.5 | LABEL-ONLY | LABEL-ONLY | 162 | 3% | 0 | 0 | Y | VAL | 'tail c/(N+1)' names N as a variable only (B-2) |
| 71.6 | LABEL-ONLY | GENERIC | 112 | 2% | 0 | 0 | Y | NEW | duplicate of 71.4 (B-6) |
| 71.7 | GENERIC | GENERIC | 273 | 1% | 0 | 0 | Y | VV | verdict + S / r-1 / p-1 by convention (B-3) |
| 71.8 | GENERIC | GENERIC | 142 | 3% | 0 | 0 | N | VAL | series, start index, sign never defined (B-4) |
| 71.9 | GENERIC | GENERIC | 11 | 12% | 0 | 400 | Y | NEW | R printed in the series (B-5) |
| 71.10 | TERM | GENERIC | 332 | 1% | 0 | 0 | Y | VAL | 'sum 1/(n(n+1)), N=' denotes S_N; REVIEW-1 M-12 ruled it not asked (B-14) |
| 72.1 | GENERIC | GENERIC | 16 | 12% | 0 | 26 | P | VAL | two parts, two deltas computed; answer is the linear one only (hidden choice) |
| 72.2 | GENERIC | GENERIC | 3 | 36% | 0 | 0 | Y | VERD | 3-way continuity class, never asked |
| 72.3 | GENERIC | GENERIC | 4 | 29% | 0 | 0 | Y | VERD | inf/sup attainment pair |
| 72.4 | GENERIC | GENERIC | 2 | 54% | 0 | 0 | Y | VERD | compact?; pole data unexplained |
| 72.5 | GENERIC | GENERIC | 2 | 54% | 0 | 0 | P | VERD | f as coefficient list (convention) |
| 72.6 | GENERIC | GENERIC | 144 | 3% | 0 | 24 | P | VAL | min,max; f as coefficient list |
| 72.7 | GENERIC | GENERIC | 187 | 2% | 0 | 0 | Y | VAL | delta |
| 72.8 | GENERIC | GENERIC | 3 | 59% | 213 | 0 | Y | VERD | same surface template as 72.2 |
| 72.9 | TERM | GENERIC | 201 | 6% | 0 | 47 | Y | VAL | 'right sum, n cells on [a,b], f' denotes the Riemann sum |
| 72.10 | GENERIC | GENERIC | 35 | 6% | 0 | 131 | P | VAL | 'f=c0,c1,c2 on I' coefficient convention; answer min,max of 3 goals |
| 73.1 | TERM | GENERIC | 375 | 1% | 0 | 7 | Y | VAL | closed complex expression |
| 73.2 | LABEL-ONLY | LABEL-ONLY | 198 | 2% | 0 | 0 | Y | VAL | 'z=..., n=..' labels; z^n not named |
| 73.3 | GENERIC | GENERIC | 8 | 32% | 0 | 248 | P | VAL | 'n, d, pair' ; \|z_i-z_j\|^2 not named; d unexplained |
| 73.4 | TERM | LABEL-ONLY | 250 | 2% | 0 | 17 | Y | VAL | 'w=(a)z+b, z=z0' defines w |
| 73.5 | TERM | GENERIC | 8 | 20% | 0 | 0 | Y | VERD | surface is a proposition (z on circle/line); answer its truth value |
| 73.6 | GENERIC | GENERIC | 2 | 62% | 0 | 0 | Y | VERD | conj_forced? never asked |
| 73.7 | TERM | GENERIC | 239 | 30% | 0 | 16 | Y | VV | Mobius term at z0; 'pole' branch |
| 73.8 | TERM | LABEL-ONLY | 91 | 4% | 0 | 19 | Y | VAL | 'w=...' closed term |
| 74.1 | LABEL-ONLY | GENERIC | 376 | 0% | 0 | 31 | Y | VAL | 'n=5' label; x_n not named |
| 74.2 | GENERIC | GENERIC | 5 | 39% | 0 | 214 | Y | VAL | count of reachable vertices, never asked |
| 74.3 | GENERIC | GENERIC | 179 | 32% | 0 | 0 | P | VV | topo order tie-break (smallest first) hidden; cycle branch |
| 74.4 | GENERIC | GENERIC | 42 | 23% | 0 | 160 | P | VAL | target vertex (the last one) hidden |
| 74.5 | GENERIC | GENERIC | 69 | 4% | 0 | 0 | Y | VAL | MST weight |
| 74.6 | LABEL-ONLY | LABEL-ONLY | 6 | 33% | 0 | 0 | Y | VAL | 'edit s=, t=' label |
| 74.7 | GENERIC:306+LABEL-ONLY:94 | LABEL-ONLY | 62 | 15% | 0 | 52 | P/Y | VAL/VV | 'lcs s=,t=' label; min coins vs count of ways hidden; inf branch; knapsack / grid paths |
| 74.8 | GENERIC | GENERIC | 74 | 4% | 0 | 100 | Y | VAL | x2 not named |
| 74.9 | GENERIC | GENERIC | 19 | 33% | 0 | 10 | P | VV | (c,n0) witness not unique; not_O branch |
| 74.10 | GENERIC | GENERIC | 43 | 6% | 0 | 306 | P | VAL | target vertex hidden |
| 75.1 | GENERIC | GENERIC | 6 | 38% | 143 | 143 | Y | VERD | accept/reject/stuck@k |
| 75.2 | GENERIC | GENERIC | 7 | 33% | 0 | 134 | P | VAL | count of reachable subsets incl. empty set, convention |
| 75.3 | GENERIC | GENERIC | 2 | 55% | 0 | 0 | Y | VERD | accept/reject |
| 75.4 | GENERIC | GENERIC | 4 | 27% | 0 | 0 | P | VERD | derivable or reject:<reason>, reason taxonomy hidden |
| 75.5 | GENERIC | GENERIC | 2 | 56% | 0 | 361 | Y | VAL | output = last gate, convention |
| 75.6 | GENERIC | GENERIC | 4 | 34% | 0 | 0 | Y | VERD | sat/unsat or satisfied/falsified |
| 75.7 | MISLEADING | GENERIC | 5 | 40% | 0 | 0 | Y | VAL | surface says 'resolve ...' (asks for the resolvent); answer is its width |
| 75.8 | GENERIC | GENERIC | 2 | 52% | 0 | 328 | Y | VAL | final bit |
| 76.1 | GENERIC | GENERIC | 70 | 6% | 0 | 100 | Y | VAL | y'(x0) not named |
| 76.2 | GENERIC | GENERIC | 14 | 15% | 0 | 186 | Y | VAL | y(x0) not named |
| 76.3 | GENERIC | GENERIC | 44 | 10% | 0 | 76 | Y | VAL | fixed point / limit not named |
| 76.4 | GENERIC | GENERIC | 4 | 31% | 0 | 0 | Y | VERD | class list + system verdict |
| 76.5 | GENERIC | GENERIC | 5 | 46% | 0 | 0 | Y | VERD | class list |
| 76.6 | LABEL-ONLY | GENERIC | 260 | 2% | 0 | 84 | Y | VAL | 'M, t, x0' labels; x_t not named |
| 76.7 | GENERIC | GENERIC | 376 | 1% | 0 | 1 | P | VAL | C of the closed form K/(1+Ce^-rt), form hidden |
| 76.8 | GENERIC | GENERIC | 55 | 12% | 0 | 0 | Y | VV | L + classes |
| 77.1 | TERM | GENERIC | 261 | 5% | 3 | 3 | Y | VAL | round_half_up(v, dp) term |
| 77.2 | GENERIC | GENERIC | 80 | 29% | 0 | 20 | Y | VV | relative error; undefined branch |
| 77.3 | GENERIC | GENERIC | 117 | 32% | 0 | 0 | Y | VV | bracket after k halvings; no_sign_change branch |
| 77.4 | LABEL-ONLY | GENERIC | 217 | 26% | 0 | 7 | Y | VV | 'x0' label implies x1; zero_derivative branch |
| 77.5 | TERM | GENERIC | 82 | 9% | 0 | 67 | Y | VAL | 'midpoint n for f on [a,b]' term |
| 77.6 | TERM | GENERIC | 92 | 23% | 0 | 70 | Y | VV | difference quotient term; undefined branch |
| 77.7 | TERM | LABEL-ONLY | 150 | 28% | 0 | 25 | Y | VV | 'kappa=\|x f'/f\| for f at x' defines kappa |
| 77.8 | GENERIC | GENERIC | 53 | 4% | 0 | 0 | Y | VAL | x1 after bisection + Newton |
| 78.1 | TERM:290+MISLEADING:110 | GENERIC | 61 | 21% | 0 | 0 | Y | VAL/VERD | KL(p\|\|q) term denotes a number; answer is finite/infinite; H(...) / H(p,q) term |
| 78.2 | GENERIC | GENERIC | 5 | 22% | 0 | 242 | N | NEW | 'dyadic' = partial MI over dyadic cells, not a named quantity; goal line says I(X;Y) |
| 78.3 | LABEL-ONLY | LABEL-ONLY | 13 | 12% | 0 | 400 | Y | VAL | choose MLE among listed theta |
| 78.4 | GENERIC | GENERIC | 142 | 4% | 0 | 32 | Y | VAL | MSE not named |
| 78.5 | GENERIC | GENERIC | 4 | 38% | 0 | 252 | Y | VAL | argmin model index |
| 78.6 | GENERIC | GENERIC | 61 | 6% | 0 | 64 | Y | VAL | answer z=w.x+b; the grad ratio in the question is a second, copyable fact |
| 78.7 | GENERIC | GENERIC | 135 | 2% | 0 | 2 | Y | VAL | Brier score not named |
| 78.8 | GENERIC | GENERIC | 3 | 37% | 0 | 242 | Y | VAL | VC dimension not named |
| 78.9 | LABEL-ONLY | LABEL-ONLY | 28 | 16% | 0 | 49 | Y | VAL | H ; theta |
| 79.1 | GENERIC | GENERIC | 2 | 58% | 0 | 0 | Y | VERD | consistent? |
| 79.2 | GENERIC | GENERIC | 259 | 1% | 0 | 0 | Y | VAL | scale factor of Q |
| 79.3 | GENERIC | GENERIC | 2 | 51% | 0 | 0 | Y | VERD | dimensionless? |
| 79.4 | TERM | GENERIC | 103 | 6% | 0 | 57 | Y | VAL | 'dS/dt = a - b*c' term |
| 79.5 | TERM | LABEL-ONLY | 134 | 5% | 0 | 35 | Y | VAL | one-unknown equation in x |
| 79.6 | GENERIC | GENERIC | 52 | 6% | 0 | 48 | Y | VAL | sensitivity sum, label delta |
| 79.7 | ASKS | GENERIC | 58 | 5% | 0 | 33 | Y | VAL | 'predict r=2' asks for I at r=2 (I is the column name) |
| 79.8 | GENERIC | GENERIC | 229 | 2% | 0 | 14 | Y | VAL | net;scale |
| 80.1 | LABEL-ONLY | LABEL-ONLY | 41 | 6% | 0 | 0 | P | VAL | 'mu:' label; mu of which set (A∪B) hidden |
| 80.2 | GENERIC | GENERIC | 130 | 3% | 0 | 51 | Y | VAL | ∫f dμ; same surface template as 80.3 |
| 80.3 | GENERIC | GENERIC | 269 | 2% | 0 | 41 | P | VAL | E = ∫f dμ/μ(Ω); same surface as 80.2 with another answer |
| 80.4 | GENERIC | GENERIC | 71 | 13% | 0 | 187 | P | VAL | F(t) vs survival: title names both |
| 80.5 | GENERIC | GENERIC | 24 | 28% | 0 | 32 | Y | VV | c or no_c / no_density |
| 80.6 | LABEL-ONLY | LABEL-ONLY | 116 | 4% | 0 | 0 | Y | NEW | answer image is printed in the question (400/400, notation changed) |
| 80.7 | LABEL-ONLY | LABEL-ONLY | 262 | 2% | 0 | 32 | Y | VAL | 'E[X\|B]' labels; E[X] not named |
| 80.8 | GENERIC | GENERIC | 58 | 13% | 0 | 166 | Y | VAL | E |
| 81.1 | GENERIC | GENERIC | 2 | 52% | 179 | 0 | Y | VERD | metric? |
| 81.2 | GENERIC | GENERIC | 5 | 27% | 0 | 125 | N/Y | NEW/VAL | 'N sample points' never listed; \|B\| of a finite ball |
| 81.3 | GENERIC | GENERIC | 2 | 52% | 0 | 0 | Y | VERD | connected? |
| 81.4 | GENERIC | GENERIC | 2 | 53% | 0 | 0 | Y | VERD | compact? |
| 81.5 | GENERIC | GENERIC | 2 | 54% | 0 | 0 | Y | VERD | continuous? |
| 81.6 | GENERIC | GENERIC | 2 | 54% | 0 | 0 | Y | VERD | path connected? |
| 81.7 | GENERIC | GENERIC | 2 | 52% | 0 | 0 | Y | VERD | homeomorphism possible? |
| 81.8 | GENERIC | GENERIC | 3 | 50% | 0 | 364 | Y | VAL | \|B\| |
| 82.1 | GENERIC | GENERIC | 2 | 51% | 0 | 0 | Y | VERD | identity law |
| 82.2 | GENERIC | GENERIC | 3 | 37% | 0 | 0 | Y | VERD | 3-way composite verdict |
| 82.3 | GENERIC | GENERIC | 2 | 54% | 0 | 0 | Y | VERD | commutes? |
| 82.4 | TERM | GENERIC | 60 | 4% | 0 | 190 | Y | VAL | 'product <f,g>@k' / 'coproduct [f,g]@inr k' term |
| 82.5 | GENERIC | GENERIC | 2 | 53% | 0 | 0 | Y | VERD | functorial? |
| 82.6 | GENERIC | GENERIC | 2 | 54% | 0 | 0 | Y | VERD | natural? |
| 82.7 | GENERIC | GENERIC | 2 | 53% | 0 | 0 | Y | VERD | factors? |
| 82.8 | GENERIC | GENERIC | 2 | 53% | 0 | 0 | Y | VERD | same surface as 82.5, other labels |
| 83.1 | GENERIC | GENERIC | 27 | 12% | 0 | 14 | Y | VAL | eigenvalues of the covariance never named |
| 83.2 | GENERIC | GENERIC | 276 | 30% | 0 | 0 | Y | VV | least-squares beta; no_unique branch |
| 83.3 | TERM | GENERIC | 142 | 2% | 0 | 0 | Y | VAL | 'v reduced mod p and q, combined mod pq' denotes v mod pq |
| 83.4 | GENERIC | GENERIC | 18 | 24% | 0 | 44 | P | VAL | min or max of x^2 not said |
| 83.5 | GENERIC | GENERIC | 256 | 2% | 0 | 2 | Y | VAL | orbit count not named |
| 83.6 | GENERIC | GENERIC | 50 | 7% | 0 | 2 | Y | VAL | answer \|iz\|^2; probe point is a second object |
| 83.7 | GENERIC | GENERIC | 323 | 1% | 0 | 0 | Y | VAL | beta |
| 83.8 | GENERIC | GENERIC | 17 | 11% | 0 | 17 | P | VAL | 'pm-2' distribution only by convention; max variance not named |
| 84.1 | LABEL-ONLY | GENERIC | 5 | 56% | 0 | 381 | Y | VAL | 'BFS_layers@0' label |
| 84.2 | GENERIC | GENERIC | 18 | 7% | 0 | 0 | Y | VERD | <thm>_applies / _blocked |
| 84.3 | GENERIC | GENERIC | 2 | 52% | 0 | 0 | N | NEW | claim (g∘f)^-1 = f^-1∘g^-1 never stated; 'cand g⁻¹∘f⁻¹' only |
| 84.4 | GENERIC | GENERIC | 16 | 9% | 0 | 0 | Y | NEW | answer range = 'base n=a, window to b' copied 400/400 |
| 84.5 | GENERIC | GENERIC | 2 | 52% | 0 | 0 | Y | VERD | attained / no_solution |
| 84.6 | GENERIC | GENERIC | 52 | 6% | 0 | 0 | Y | VAL | modular inverse not named |
| 84.7 | GENERIC | GENERIC | 2 | 52% | 0 | 0 | Y | NEW | answer fixed by the word even/odd (2 answers) |
| 84.8 | GENERIC | GENERIC | 2 | 56% | 0 | 0 | Y | VERD | accepted / stale |
| 84.9 | GENERIC | GENERIC | 194 | 2% | 0 | 0 | Y | VAL | orbit_stab product not named |
| 84.10 | GENERIC | GENERIC | 7 | 30% | 0 | 279 | P | VAL | BFS root unstated; degree_sum is given data |

## 7. Tool-record status per class

| class | stages | status a family file can give the old lane |
|---|---:|---|
| ASKS | 1 (79.7) | `record` is possible (the question fixes the target). Unchecked: the model family (I = C/r²) is not stated; the three points fit it exactly, so the Lean statement must pin C from the data. |
| TERM | 16 | Needs a maintainer ruling. If "the question's term denotes the answer" counts as asking, these lanes can be `record` (only one of 12 frames even says "compute"). Under REVIEW-1 M-12 as applied to 71.10, all 16 are `beside`. |
| LABEL-ONLY, GENERIC, MISLEADING | 104 | `beside` (or `none` where no corrected question of the instance exists). |

Stages where a sibling cannot reuse the old instance (fix NEW), so the row is
`none` or needs a new instance design:

- 71.1 (no sequence, G9 B-1), 71.6 (duplicate of 71.4, B-6), 71.9 (radius printed, B-5).
- 78.2: the answer `dyadic=1/6` is the part of I(X;Y) over cells whose ratio is a power of 2. That is not a named quantity, and the trace goal line says `I(X;Y)`.
- 80.6: the answer image is printed in the question, 400/400 (`image [-2,0]` → `image=-2..0`). My string leak test missed it because the notation changes.
- 81.2 sub-lane `inside=` (193/400): the question says `5 sample points` and never lists them. The answer cannot be derived.
- 84.3: the claim under test, (g∘f)⁻¹ = f⁻¹∘g⁻¹, is never stated; the question gives only `cand g⁻¹∘f⁻¹`.
- 84.4: the answer range is `base n=a, window to b` copied, 400/400.
- 84.7: 2 answers, fixed by the word `even` or `odd` in the question (210/210 and 190/190).

## 8. Sibling fix patterns

Three question shapes cover every non-NEW lane. The slot text differs per
stage.

| pattern | shape | stages | distinct answer quantities to name |
|---|---|---:|---:|
| VAL | "<data>. Find <quantity>." | 69 | 56 labels; shared by 2-3 stages: least N (71.2, 71.3, 71.5), δ (72.1, 72.7 and 79.6's `delta`), w (73.1, 73.4, 73.8), x_n (74.1, 74.8, 77.8), I, E, min and max, d(v), \|B\|, BFS layers |
| VERD | "<data>. Decide whether <P>. Answer <A> or <B>." | 32 | 27 verdict predicates (two or three labels each) |
| VV | "<data>. Decide whether <P>. If <A>, give <X>; else give <Y>." | 14 | 17 labels (71.4, 71.7, 73.7, 74.3, 74.7 coin, 74.9, 76.8, 77.2-77.4, 77.6, 77.7, 80.5, 83.2) |
| NEW | new instance design, not a question fix | 9 | see §7 |

(Counts add to 124 because 74.7, 78.1 and 81.2 have sub-lanes in two
patterns.)

Estimate: one sibling question builder with the three shapes, plus about 100
slot texts (56 + 27 + 17). The code already has one objective per op:
`verified_goal_steps._GOALS` has 110 entries for the 110 ops these stages
emit. It is not a drop-in source for the slot text. In at least 27 stages the
trace `goal:` line joins several objectives with ∧ while the answer gives one
(for example 73.1, 78.6, 83.5, 84.10), and in at least 5 stages the single
goal names a different quantity than the answer (74.2 `d_G(s,·)` vs
`reachable=`, 81.6 `d_G(s,·)` vs `path_connected`, 84.6 `gcd,(u,v)` vs
`inv=`, 78.2 `I(X;Y)` vs `dyadic=`, 84.3 `g∘f` vs `inverse_reversal_holds`).
These counts come from reading the goal dump, not from a detector. The P
lanes also need the hidden choice written into the slot: which vertex (74.4,
74.10), which of two deltas (72.1), which set (80.1), min or max (83.4), CDF
or survival (80.4), the tie-break (74.3), the witness convention (74.9),
the closed form (76.7), the coefficient order (72.5, 72.6, 72.10), the BFS
root (84.10).

Grouped by builder file (`verified_goal_breadth_cN.py`): c1 bands 72-73 (18
stages: 6 TERM, 12 need a request), c2 bands 74-76 (26 stages, 0 TERM), c3
bands 77-80 (33 stages, 7 TERM, 1 ASKS), c4 bands 81-84 (34 stages, 2 TERM).

## 9. Other findings (not the question defect)

- Same surface template, different stage: 72.2/72.8, 80.2/80.3 (answer `I=`
  in one, `E=` in the other), 82.5/82.8, 71.4/71.6. Only the stage decides
  the target.
- 72.1 computes δ for two functions and answers only the first.
- 77.2 trace uses f′(x) and Δx, which the question does not give (the answer
  itself is derivable from the question as |dA|/|f(x)|).

## 10. What I did not verify

- No tool record or Lean statement was written or run. The status column in
  §7 is a class rule, not a probe result.
- Derivable (Y/P/N) and the TERM class are hand judgements. A second reader
  may move borderline stages (73.5, 83.3, 74.1, 80.7) between TERM,
  LABEL-ONLY and GENERIC.
- Seeds 1-400 only, difficulty 1.0 only, case `standard` only.
- The value-in-question column is a string test. It misses notation changes
  (it scored 80.6 and 84.4 as 0 while both copy the answer 400/400). I found
  those two by hand; others of that kind can exist.
- The goal-line mismatch counts in §8 are from reading, not a detector.
