# Band C Summary — stages 31.x–49.x (Fable exemplar agent, 2026-07-19)

## Family files

| File | Stages | Generator source |
|---|---|---|
| F31-probability-stats.md | 31.1–31.15 | probability_stats.py |
| F32-33-linear-algebra.md | 32.1–33.12 | linear_algebra.py |
| F34-boolean-logic.md | 34.1–34.12 | boolean_logic.py |
| F35-discrete-structures.md | 35.1–35.13 | discrete_structures.py |
| F36-calculus-foundations.md | 36.1–36.13 | calculus_foundations.py |
| F37-ml-math-bridge.md | 37.1–37.12 | ml_math_bridge.py |
| F38-40-abstract-algebra.md | 38.1–40.12 | abstract_algebra/{groups,rings,assembly}.py |
| F41-49-rounded-closure.md | 41.1–49.6 | rounded_closure.py (file spans 41–57; 50+ is band D) |

All exemplar arithmetic machine-verified (single throwaway script, 50/50
checks pass). Every exemplar builds under trace_dsl constraints (≤10 lines,
given/goal/answer order, check|qed present, groundedness, no ≥4-word prose,
relational symbols on constrained ops).

## Worst findings (ranked)

1. **Dead case sampler in rounded_closure (41–57)** —
   rounded_closure.py:2307 never rng-samples the case; production data is
   always the `standard` branch, and 44–48's standard branches contain no
   rng at all → literally one dataset per substage (triage 1 distinct
   answer). All the edge/zero/boundary/reject machinery is unreachable dead
   code. Band D inherits this bug for 50–57.
2. **Stage 40 fully degenerate** — 12/12 substages answer `proof assembled`
   from a liturgy with keyword-salad `subgoal:` filler. Unsalvageable as
   premised; replacement executes theorems numerically (orbit–stabilizer,
   class equation, CRT, refutation-with-witness). 40.1–40.9 duplicate 38/39
   content; recommend shrinking stage 40.
3. **Stage 38 has zero negative instances** — 8 of 18 substages emit one
   constant verdict forever ("closure holds", "associative", "divides",
   "normal", …); validators are *named*, never executed in-trace. Fix =
   broken-table sampler + witness lines + computed-object answers.
4. **Hardcoded data band-wide (31–37)** — rng picks only among ≤6 fixed
   per-case datasets (32/33/36/37 builders take `_rng` and never use it).
   The entire band is memorizable as a few hundred (question → answer)
   pairs.
5. **b64 blobs in the target channel (31, 34, 35, 41–49)** — 100–300 token
   base64 line the model must reproduce, embedding the ANSWER. Worst
   possible SNR; also step-token wraparound past `<|9|>` in every assembly
   lane.
6. **37.1–37.4 transcendental float answers** — 12-sig-digit floats no
   trace can derive (plus a literal `-0` answer artifact). Redesigned to
   exact dyadic/log₂ formulations that keep the ML semantics.
7. **36.2 answer stated in the question** (`slope=m` given, answer=m) and
   **33.6 tautology** (A constructed as PDP⁻¹ then compared to itself) —
   two lanes that verify nothing by construction.

## Cross-cutting redesign rules applied in every family file

- Sample data from ranges; case types become weighted samplers
  (reject/edge ≤15%), never fixed datasets.
- Verdict answers survive only when both outcomes are reachable and the
  trace exhibits the deciding computation (witness line `wit:` for
  failures, `eq_iff:` for equality conditions, `gap:` consumed for
  inequalities).
- Constant-string assembly answers die; assemblies become citation traces
  (`fact Fk:` leaves feeding a computed terminal answer).
- Serialization noise dies: no Python-repr tuples of strings, no
  little-endian coefficient tuples, no b64.

## Oracle migration map (for the implementation wave)

| Oracle | Current trace coupling | Verdict |
|---|---|---|
| probability_stats, boolean_logic, discrete_structures, rounded_closure | b64 `data=` line | ORACLE-UPDATE: read structured dict from Problem metadata (preferred) or parse question surface. Trace surface otherwise FREE — lowest-risk migrations. |
| linear_algebra, calculus, ml_math | `given: family=` k=v + answer from `prove_leaf:` | ORACLE-UPDATE: answer source → problem.answer; given-parser accepts new literals or metadata dict. ml_math additionally NEW-OP for exact dyadic info-theory forms. |
| abstract_algebra | re-runs every `check: finite_*_validator=...` line | KEEP-PARSEABLE option (retain one validator line per leaf) or register `use: <validator>(<args>)` shape. NEW-OP: group_axioms_witness, crt_solve, class_equation_terms. |

Brief's trap acknowledged: none of these oracles verify arbitrary trace
lines; new `eval:` ledgers must be generator-computed from the same mathlib
calls that produce the answer. Recommended oracle extensions per family:
verify named witnesses and gap/eq_iff consistency so right-answer/fabricated-
work traces refute.

## Must-not-miss for implementers

- Fix `rounded_closure.generate` case sampling BEFORE any per-lane work —
  otherwise redesigned lanes still emit one dataset.
- 38.7 vs 38.8 currently the same skill; the split (enumeration ledger vs
  ord=n/gcd theorem) is deliberate in the redesign.
- Merges proposed: 34.2/4/5/10 → one mutated-pair equivalence lane;
  38.2–38.6 → one axiom-audit lane with broken tables; 35.3→35.4;
  44.1→44.2; 46.1→46.5; 41.4/43.3 Catalan double-booking → fold one.
- Deaths proposed: 31.12 (center±margin arithmetic), 42.6 ("tight"
  constant), 40.1–40.9 (as duplicates; slots repurposed).
- Alignment: 44/45 must share the gap/eq_iff grammar band A defines for
  13.9–13.16 (same skills, lower depth — review mixing should see one
  format).
- Unused import `equivalence_classes` in discrete_structures.py = free
  missing lane (count equivalence classes; numeric varied answers).
