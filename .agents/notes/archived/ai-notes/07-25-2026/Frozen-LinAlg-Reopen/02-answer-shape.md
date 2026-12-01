# Answer shape: the AIME-shaped metric, measured

**Date:** 2026-07-25. Commits `cf6497e`, `8188050`. Harness:
`scripts/audit_answer_shape.py`.

## I OVERSTATED THE ORIGINAL CLAIM

I said: *"Every answer is a short scalar graded by exact match. That's an
AIME-shaped metric on an IMO-shaped goal."* the maintainer pushed back with *"AIME
shaped, just most of them."* **He was right and I was wrong.** Measured over
1088 stages:

| shape | share |
|---|---|
| integer | 40.8% |
| symbolic | 23.5% |
| labelled (`name=value`) | 15.1% |
| other | 8.3% |
| rational | 5.2% |
| tuple/matrix | 3.8% |
| decimal | 1.8% |
| verdict / rejection | 1.5% |

**Short scalars are 47.9% — under half.** The shape claim was wrong.

## THE REAL GAP IS EPISTEMIC TYPE, NOT SHAPE

The distinction that survives is not scalar-vs-structured. A labelled answer
like `w=3−2i` is exactly as much "execute a procedure" as an integer is. The
split that matters:

- **COMPUTED VALUE** — the answer is the output of a procedure.
- **WITNESS** — the answer is an object that CERTIFIES a claim: a
  counterexample, a least failing case, an extremal configuration.

**Only 5.1% of stages (56/1088) ask for a witness.** That is the gap, and it
needs no second grading channel: a witness is a short string, so exact match
grades it exactly as cheaply as a number, while producing one is proof-shaped
work.

## WHAT WAS FIXED

**7 of 13 pure coin-flip stages** now answer verdict + the quantity that
decides it. A coin flip scored 50% on every one of them.

| stage | before | after | modal answer |
|---|---|---|---|
| 32.11 | yes/no | `yes,c=(2,−3)` / `no,det_t=17` | 50% → 4.8% |
| 33.1 | yes/no | `yes,det=30` / `no,k=1` | 50% → 3.4% |
| 33.5 | yes/no | `yes,Av=[6,−2]` / `no,r=[0,4]` | 50% → 3.8% |
| 33.6 | yes/no | `yes,AP=[[..]]` / `no,R=[[..]]` | 50% → 0.2% |
| 33.11 | yes/no | `yes,m=(4,8)` / `no,m=(2,−16)` | 50% → 1.8% |
| 34.8 | true/false | `true,checked=4` / `false,x=12` | 50% → 8.1% |
| 42.2 | feasible/rejected | `feasible,m=4` / `rejected,nd=7` | 50% → 13.0% |

Plus **42.5**, a different shape of the same defect: it was solved 100% by
"take the largest number in the question", and a test ASSERTED that at 100% as
a documented difficulty. Asking for the *least* value at or above the average
is equally valid and equally unique but needs the comparison. 100% → 29%.

## THE TRAP: NON-UNIQUE WITNESSES

32.11's dependent-column lane has infinitely many coefficient pairs
(`t = m·c1 + 0·c2 = (m−k·j)·c1 + j·c2`). An unconstrained coefficient witness
would be exactly the unlearnable target noise this whole audit removes. The
convention — a redundant column takes coefficient 0 — is **declared in the
trace and enforced by a test that reconstructs the target from the emitted
coefficients**. Same reasoning made 34.8's counterexample the LEAST one.

## EVERY ORACLE RECOMPUTES ITS WITNESS

Each certification oracle derives the witness from `cert_payload` alone, so a
generator that computes the wrong witness fails certification instead of
certifying its own mistake. **Mutation-tested:** flipping the sign of 33.6's
residual in the generator only, or making 42.2 emit `m=n·d` instead of
`n·d/2`, both fail certification.

## I NEARLY EDITED DEAD CODE

`rounded_closure.py:785-798` contains `answer = f"witness>={average}"` (42.5)
and `answer = "tight"` (42.6) — a template and a constant, the worst version of
this defect. **Both are dead.** Bands 41-49 generate through
`rounded_closure_bandc.py`, which returns before that code is reached; the live
42.5/42.6 answers were already witness-shaped. A subagent reported the legacy
code and I nearly acted on it. Caught by GENERATING a sample instead of reading.

## STILL OPEN

- **6 coin-flip stages remain**: 34.1, 52.6.3, 71.4, 71.6, 71.7, 79.1.
- **34.1 needs a task redesign, not a witness.** It evaluates a Boolean formula
  at one assignment, so its answer is inherently one bit. The honest fix is to
  ask for the truth VECTOR over all assignments — which is what "Truth Table
  Evaluation" should mean anyway. That is a design change, not a format change,
  so it was not rushed in before a run.
- **The census undercounts verdicts.** 42.4 answers `2-colorable`/`obstructed`,
  which classifies as "symbolic" rather than "verdict". Two-answer stages whose
  verdict words contain letters slip past the shape filter; the `distinct <= 2`
  column is the reliable one.
- **Wave B proper** (new counterexample / pigeonhole / induction substages) is
  still unbuilt. Placement research is done: band 39 is the natural home
  (39.3-39.8 are the only NUMBER_THEORY substages in 34-41), the wiring is 8
  files, and forward-only schedule extension is compatible with an existing
  checkpoint (`curriculum/state.py:380-384`).
