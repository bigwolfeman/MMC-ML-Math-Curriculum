# Family 29 — Lean/Z3 Formal Bridge (29.1–29.10)

## 1. Family map

`src/olympiad_data/generators/formal_bridge.py` (380 lines; 10 substages, one
lane each). Every trace consumes a **hash-pinned offline artifact**:
`formal_artifact: path=src/olympiad_data/certification/fixtures/...;
sha256=…; backend=z3|lean4; status=verified`, certified by
`certification/formal_artifacts.py`.

## 2. Diagnosis

**Structural answer collapse: 10/10 substages, one fixture each.** The
artifact is a fixed file, so the statement, the trace, and the answer
(`offline artifact accepted`, `kernel checked`, …) are byte-constant per
substage — 29 is ten flashcards. This is *partially* inherent (a checked
artifact cannot be sampled at generation time), but the current design wastes
the freedom it does have:

- The certified STATEMENT's mathematical content never reaches the answer.
  29.1's fixture certifies `x ≡ 1 mod 6 ∧ x ≡ 7 mod 10 is satisfiable` — the
  witness (x=37: 37=6·6+1 ✓, 37=3·10+7 ✓, verified) is computable by the model
  from the stated congruences, yet the answer is the constant acceptance
  string.
- `signals: artifact hash problem fingerprint proof-source hash toolchain
  provenance` — a 4+-word prose run of pure liturgy.
- The sha256 in the trace is fine (it is copy-from-question data if the
  question states it; currently it is NOT in the question → a 64-hex
  ungrounded literal the model must hallucinate. It never varies, so it is
  memorized — but that is exactly Bayes-guessing training).

## 3. Redesign

1. **Fixture pools.** Each substage gets a pool of 5–10 pre-verified artifacts
   (one-time offline cost: run Z3/Lean once per fixture, pin hashes). The
   sampled fixture's statement appears in the question verbatim.
2. **Answer = the certified statement's computed content**, derivable by the
   model AND certified by the artifact:
   - 29.1 (Z3 arithmetic): the witness — `37 mod 30` for the sample pair.
   - 29.2 (Z3 branch): the branch verdict per sampled residue system.
   - 29.3 (Z3 contradiction): the clashing pair datum.
   - 29.4 (Lean statement parse): the parsed normal form (as 24.15).
   - 29.5 (Lean skeleton): base + step instance values (as 26.2).
   - 29.6/29.7 (checked proof / cross-oracle): the theorem's instantiated
     conclusion.
   - 29.8 (autoformalization REJECTION): the named defect atom (which
     precondition/typing failed) — pool of planted defects.
   - 29.9 (manifest): count + backends of listed artifacts (varies with pool).
   - 29.10 (C4 assembly): the assembled target value.
3. **Groundedness of the hash**: the question (or a `given:` copied from it)
   must state the sha256 prefix the trace cites; the trace never introduces
   hash material the model cannot see. Recommended surface: question carries
   `artifact=stage29_1_pool3.json sha256:32f0…` and the trace's
   `formal_artifact:` line repeats it.
4. Trace shape: keep the TRACES-conventional assembly lines that
   `formal_artifacts.py` + `proof_graph` parse; delete `signals:` liturgy per
   family_24_27 Delta A.

### Exemplar — 29.1 with pool + computed answer

Q: *"Offline Z3 artifact `stage29_1_pool3.json` (sha256 32f0…) certifies: $x\equiv 1 \pmod 6\ \wedge\ x\equiv 7 \pmod{10}$ is satisfiable. Cite it and give the least witness."*

```text
<|0|> given: x≡1 (mod 6), x≡7 (mod 10); artifact=stage29_1_pool3 sha=32f0
<|1|> goal: least x≥0; artifact citation
<|2|> claim: P0 = statement bound, sha=32f0  [artifact]
<|3|> sub: x=7+10t → 7+10t≡1 (mod 6) → 4t≡0 (mod 6)
<|4|> rw: 2t≡0 (mod 3) → t≡0 (mod 3)
<|5|> eval: t=0 → x=7; lcm(6,10)=30
<|6|> check: 7=6+1 ✓; 7 mod 10 = 7 ✓
<|7|> answer: 7 mod 30
```

plus the trailing oracle line, outside the ≤10-line numbered budget (NEW op to
register: `formal_artifact`):

```
formal_artifact: path=fixtures/formal_bridge/stage29_1_pool3.json; sha256=32f0…; backend=z3; status=verified
```

(Verified: x=7 satisfies both — 7≡1 mod 6, 7≡7 mod 10; so least witness is 7,
class 7 mod 30. Note the ORIGINAL fixture text's implied witness 37 is the
second element of the class; the model's derivation catches this — exactly the
kind of arithmetic the answer channel should carry.)

## 4. Coverage report

- 29 never shows a REFUTED artifact being *rejected for hash mismatch* — the
  provenance skill it exists to teach. Add one lane (≤15%): stated sha ≠ cited
  sha → `gate: sha mismatch ✗` → answer names the defect.
- No substage connects an artifact to the stage-24–27 machinery it certifies
  (e.g. a 26.9 descent trace citing a Lean artifact as its wf discharge).
  29.7 "cross-oracle" is the natural home; currently it is another flashcard.

## 5. Cert-oracle notes

- `formal_artifacts.py`: parses the `formal_artifact:` line and verifies
  path/sha/backend/status against fixtures — KEEP-PARSEABLE verbatim; pools
  just add fixture files + manifest entries.
- The witness-answer does NOT break certification (the oracle reads the
  artifact line, not `answer:`), but the generator must recompute the witness
  from the fixture's statement at build time so answer and artifact can never
  drift (no phantom-certificate repeat).
- 29.10's C4 claim inherits the family_28 chained-assembly surface.
