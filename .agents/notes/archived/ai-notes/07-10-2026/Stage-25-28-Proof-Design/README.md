# Stage 25-28 Proof-Machinery Design

**Read `TRACES.md`** — the single deliverable. Design-only (no .py changes).

Contents:
- Recommended 22-30/57 arc resequencing with before/after map
  (24 ATOMS → 25 REFUTE → 26 DESCENT → 27 GEO → 28 ASSEMBLY(old 24); Stage 57 folded).
- Curriculum-wide grammar conventions (colon DSL; wf surface, directed angles,
  contradiction typing) — adopted standards for other stage agents.
- Per-stage substage tables (15+15+14+15) with cert oracle + C-level + build cost.
- ~24 example traces in the production DSL. **13 were executed through the real
  `build_certification_report()` and achieved exactly their claimed C-levels**
  (three at C3, incl. QR-contradiction with oracle-recomputed residue tables);
  the rest are tagged GATE-EXT / NEW-OP / UNVERIFIED honestly.
- Appendix A: exact grammar + verifier-recompute spec for every new op
  (`descent_wf`, geometry predicate ops, contradiction-type schema, ND schema,
  induction skeleton, invariant, witnesses) and the exact gate-extension edits.
- Open decisions for the maintainer (renumber vs reorder, 57 fold, escalation scope, etc.).
