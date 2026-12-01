# Family 38/39/40 — abstract_algebra/{groups,rings,assembly}.py (38.1–38.18, 39.1–39.16, 40.1–40.12)

## 1. Family map

- `groups.py`: one dispatcher `_standard` (112-274) + trace helpers
  `_trace/_group_check_problem/_element_order_problem/_subgroup_problem/
  _hom_problem/_normal_problem/_assembly_problem`; specs generated for
  38.1–38.18 (429-439). Backed by `mathlib/finite_groups`.
- `rings.py`: dispatcher `_standard` (128-267) + `_simple/_assembly_problem`;
  39.1–39.16. Backed by `mathlib/finite_rings`, `mathlib/polynomials_mod`.
- `assembly.py`: `_Stage40Base` + `_CASE_BANKS` (181-261); 40.1–40.12.
- Oracle: `certification/oracles/abstract_algebra.py` — parses `given:` and
  every `check: finite_group_validator=... / finite_ring_validator=... /
  polynomial_mod_validator=...` line; re-runs the named validator with the
  named parameters. Genuine re-execution.

## 2. Diagnosis

Unlike 31–37, these DO use rng — but over banks of 4-5 hardcoded tuples, and
the deeper defect is different:

**(a) The validator is named, never executed.** Quoting 38.3 sample 0:
```text
<|0|> given: group=Z_6; carrier=finite
<|1|> goal: run associativity by brute force
<|2|> signals: finite carrier permits exhaustive operation checks
<|5|> check: finite_group_validator=associativity; group=Z_6
<|7|> answer: associative
```
"Brute force" happens off-stage in the oracle. The trace teaches: given the
word `associativity`, emit `associative`.

**(b) All-positive verdict lanes.** Every instance in 38.2 (closure), 38.3
(assoc), 38.4 (identity=0), 38.5 (inverses), 38.6 (group), 38.11 (Lagrange
"divides"), 38.15 (normal), 38.17 (class equation/orbit-stabilizer) is TRUE
by construction — Z_n under addition cannot fail these. Triage: 38.2/3/4/5/6,
38.9, 38.11, 38.15 = 1 distinct answer. There is not a single broken
structure in stage 38. (39 has exactly three negatives: `Z6_bad_subset`,
`Z4_bad_bijection`, reducible poly — better, still branch-keyed.)

**(c) Verdict answers where computations exist.** 38.10 answers "index 2"
(good) but 38.11 answers the constant "divides" instead of the index; 38.13
answers the map's classification word rather than any computed object.

**(d) Stage 40 is fully degenerate.** All 12 substages answer
`proof assembled` (12/12 constant per triage) from a liturgy containing a
prose `subgoal:` line built by `_branch_words` — keyword-derived filler
("case zero boundary bijection"). Nothing is computed, checked, or even
claimed concretely. Quoting 40.7:
```text
<|2|> signals: theorem atom is gated by finite model preconditions
<|6|> prove_leaf: L_alg family=class_equation_atom value=proof_assembled
<|7|> subgoal: L_alg partition finite orbit or conjugacy data for composite_abelian_classes; case equality
<|3|> answer: proof assembled     ← 14 lines, wrapped tokens
```
38.18/39.16 assemblies: same `proof assembled` constant, 19–23 lines.

## 3. Exemplar traces (new grammar)

### 38.1 cyclic-group operation (n, a, b sampled)

Q: `In Z_12 under addition, compute 7+9.`
```text
<|0|> given: Z_12, op=+, a=7, b=9
<|1|> goal: 7+9 in Z_12
<|2|> eval: 7+9=16
<|3|> rw: 16 mod 12=16−12=4
<|4|> check: 0≤4<12 ✓
<|5|> answer: 4
```

### 38.7/38.8 element order (the repeated-addition ledger IS the trace)

Q: `Compute the order of 4 in Z_10.`
```text
<|0|> given: Z_10, element=4
<|1|> goal: ord(4)
<|2|> eval: 4→8→12 mod 10=2→6→10 mod 10=0
<|3|> eval: multiples: 4,8,2,6,0 → 5 steps
<|4|> use: ord_gcd(4,10): ord=10/gcd(4,10)=10/2=5
<|5|> check: 5·4=20≡0 mod 10 ✓
<|6|> answer: 5
```
Both the enumeration and the theorem instantiated on the same data — the
`use:` line is the transferable skill.

### 38.9 subgroup test (negative instances finally exist)

Q: `Is H={0,2} a subgroup of Z_6?`
```text
<|0|> given: Z_6, H={0,2}
<|1|> goal: H≤Z_6?
<|2|> eval: 2+2=4
<|3|> wit: 4∉{0,2} → closure fails
<|4|> check: 4∉H ✓
<|5|> answer: not_subgroup
```
Positive draw (H={0,3}): `eval: 3+3=6≡0∈H ✓`, `eval: −3≡3∈H ✓`,
`qed: closure,identity,inverse hold` → `answer: subgroup`.

### 38.10/38.11 cosets + Lagrange (answer = computed index, not "divides")

Q: `H={0,4,8} in Z_12. Compute the cosets and the index.`
```text
<|0|> given: Z_12, H={0,4,8}
<|1|> goal: cosets, [Z_12:H]
<|2|> eval: 0+H={0,4,8}
<|3|> eval: 1+H={1,5,9}, 2+H={2,6,10}, 3+H={3,7,11}
<|4|> eval: index=12/3=4
<|5|> use: lagrange(H,Z_12): 3∣12 ✓
<|6|> check: 4 cosets × 3 = 12 ✓
<|7|> answer: index=4
```

### 38.12 permutation composition

Q: `In S_3 (image notation), compute σ∘τ for σ=(1,0,2), τ=(0,2,1).`
```text
<|0|> given: σ=(1,0,2), τ=(0,2,1), (σ∘τ)(x)=σ(τ(x))
<|1|> goal: σ∘τ
<|2|> eval: τ(0)=0 → σ(0)=1
<|3|> eval: τ(1)=2 → σ(2)=2
<|4|> eval: τ(2)=1 → σ(1)=0
<|5|> check: image={1,2,0} bijective ✓
<|6|> answer: (1,2,0)
```

### 38.13/38.14 homomorphism + kernel/image (preservation spot-checked, kernel enumerated)

Q: `f: Z_12→Z_4, f(x)=x mod 4. Enumerate ker(f) and im(f).`
```text
<|0|> given: f:Z_12→Z_4, f(x)=x mod 4
<|1|> goal: ker f, im f
<|2|> eval: f(x)=0 ← x∈{0,4,8}
<|3|> eval: im f={0,1,2,3}
<|4|> use: first_iso(f): 12/|ker|=12/3=4=|im| ✓
<|5|> check: f(4)=0, f(5)=1 ✓
<|6|> answer: kernel={0,4,8};image={0,1,2,3}
```
Not-hom draw (sampled twisted map, e.g. Z_4→Z_4 with 2↦3):
`wit: f(1+1)=f(2)=3 ≠ f(1)+f(1)=2` → `answer: not_homomorphism`.

### 39.4 units (gcd ledger)

Q: `List the units of Z_12.`
```text
<|0|> given: Z_12
<|1|> goal: units
<|2|> eval: gcd(k,12)=1 ← k∈{1,5,7,11}
<|3|> check: 5·5=25≡1 ✓, 7·7=49≡1 ✓, 11·11=121≡1 ✓
<|4|> answer: {1,5,7,11}
```

### 39.7 integral domain (zero-divisor witness)

Q: `Is Z_8 an integral domain?`
```text
<|0|> given: Z_8
<|1|> goal: domain?
<|2|> wit: 2·4=8≡0, 2≠0, 4≠0
<|3|> check: 8 mod 8=0 ✓
<|4|> answer: not_domain
```
Prime draw: `use: prime(7): ab≡0 → a≡0 ∨ b≡0` + spot check →
`answer: domain`.

### 39.11 polynomial division over F_p

Q: `Divide x²+2x+3 by x+1 over F_5.`
```text
<|0|> given: F_5, f=x²+2x+3, g=x+1
<|1|> goal: f=qg+r
<|2|> rw: x²+2x+3=x(x+1)+(x+3)
<|3|> rw: x+3=1·(x+1)+2
<|4|> eval: q=x+1, r=2
<|5|> check: (x+1)(x+1)+2=x²+2x+3 ✓
<|6|> gate: deg r=0<deg g=1 ✓
<|7|> answer: q=x+1;r=2
```

### 40.x atoms — REPLACEMENT (execute the theorem numerically)

40.6 orbit–stabilizer.

Q: `Z_6 acts on itself by translation x↦g+x. Compute |orb(2)| and |stab(2)| and verify the orbit-stabilizer product equals 6.`
```text
<|0|> given: G=Z_6 ↷ Z_6, x↦g+x, point=2
<|1|> goal: |orb(2)|, |stab(2)|
<|2|> eval: orb(2)={2,3,4,5,0,1} → |orb|=6
<|3|> eval: g+2=2 → g=0 → |stab|=1
<|4|> use: orbit_stabilizer(G,2): 6·1=6=|G| ✓
<|5|> check: 6×1=6 ✓
<|6|> answer: orbit=6;stab=1
```

40.7 class equation.

Q: `S_3 has 6 elements. Write the class equation of S_3.`
```text
<|0|> given: S_3, |S_3|=6
<|1|> goal: class equation
<|2|> eval: class(id)=1
<|3|> eval: class(transpositions)=3, class(3cycles)=2
<|4|> use: class_eq(S_3): 6=1+3+2 ✓
<|5|> check: 1+3+2=6 ✓
<|6|> answer: 6=1+3+2
```
(Sampled across Z_n abelian — n singleton classes, `n=1+1+…` compressed as
`n·1` — and S_3; answers vary with the group.)

40.10 CRT.

Q: `Solve x≡2 (mod 3), x≡3 (mod 5) for 0≤x<15.`
```text
<|0|> given: x≡2 (mod 3), x≡3 (mod 5), 0≤x<15
<|1|> goal: x
<|2|> gate: gcd(3,5)=1 ✓
<|3|> eval: x≡2 (mod 3) → x∈{2,5,8,11,14}
<|4|> inv: x≡3 (mod 5) → x=8
<|5|> check: 8 mod 3=2 ✓, 8 mod 5=3 ✓
<|6|> answer: 8
```

40.11 refutation atom.

Q: `Show that Z_9 (integers mod 9) is not a field.`
```text
<|0|> given: Z_9, claim=field
<|1|> goal: refute or certify
<|2|> wit: gcd(3,9)=3≠1 → 3 has no inverse
<|3|> eval: 3·k mod 9∈{0,3,6} ∌1
<|4|> check: 3·3=9≡0 ✓
<|5|> answer: not_field:witness=3
```
The witness rides in the answer — varied and checkable.

## 4. Lane redesign

- **38.2–38.6 (axiom-check lanes) merge into one axiom-audit lane.** As
  five all-positive lanes they teach five constant words. One lane, sampled
  carrier: Z_n (always passes), plus *broken tables* (a Cayley table with one
  cell edited; a subset missing inverses) at ~40%. The trace exhibits the
  failing witness triple/cell; answer ∈
  {group, fails:closure@(a,b), fails:assoc@(a,b,c), fails:inverse@a}.
  A full associativity check does not fit 10 lines — the *witness* form does,
  and for passing draws a `use: additive_mod(n)` citation (mod-add is
  associative because Z is) is the honest certificate, not fake enumeration.
- **38.7/38.8 duplicate lanes** (both element order): differentiate — 38.7
  order via enumeration ledger, 38.8 order via `ord=n/gcd(a,n)` theorem
  with the check being one power computation. Two skills, currently one.
- **38.11** answer = index (computed), Lagrange as the `use:` line — merged
  into 38.10's surface as deeper draws.
- **38.17**: split verdicts die; answers become the orbit/stabilizer sizes
  and the class-equation string (see 40.6/40.7 exemplars — 38.17 and
  40.6/40.7 then merge; see below).
- **39.x numeric lanes (39.1/3/4/5/10-13)**: keep shapes, sample n and
  elements from ranges (n∈[4,16] appropriate per lane) instead of 5 tuples;
  traces per exemplars above.
- **39.6/39.7**: sample prime/composite ~50/50 (currently branch-keyed);
  witness form for composite, `use: prime(p)` for prime.
- **Stage 40 as a whole is unsalvageable in its current premise**
  ("assemble the atom" with constant answer). Replacement per exemplars:
  every atom lane EXECUTES its theorem on sampled data and answers the
  computed object. 40.1≈38.9, 40.2≈38.7/8, 40.3/40.4/40.5≈38.14,
  40.6/40.7≈38.17, 40.8/40.9≈39.8/39.9, 40.10 CRT (new content),
  40.11 refutation (new content), 40.12 multi-leaf citation assembly.
  Honest statement: 40.1–40.9 duplicate 38/39 content; stage 40's surviving
  unique value is {40.10 CRT, 40.11 refutation-with-witness, 40.12 citation
  assembly}. Recommend shrinking 40 to ~6 substages or repurposing freed
  slots for the missing content in §5.
- **38.18/39.16 assemblies**: keep the multi-leaf dependency structure (it
  is the best DSL-shaped thing in the band) but each `lemma:` becomes a
  `fact Fk:` with a computed payload (`fact F1: [Z_12:H]=4 [cosets]`), and
  the answer becomes the terminal computed object (e.g. the quotient's
  order or the class equation), never `proof assembled`.

## 5. Coverage report

- MISSING: any non-cyclic group beyond S_3/V4 tokens (D_4 is the natural
  next carrier and fits finite validators); no group ACTION on a set other
  than itself; no order-of-element vs order-of-group divisibility question
  asked numerically (only as constant "divides"); no generator/cyclicity
  test lane ("is Z_8's element 3 a generator?" — varied yes/no with the
  power ledger); no ring characteristic lane; no explicit CRT before the
  40.10 replacement (39 never does CRT despite `crt_product_bijection`
  naming it in 39.16's liturgy).
- Negative-instance coverage: stage 38 currently has ZERO false claims —
  worst in band C. The broken-table sampler is the single highest-value
  addition to the abstract-algebra band.
- 38.16/39.9 quotient answers ("quotient order k") are good target shapes —
  keep, sample n and the ideal/subgroup.
- Polynomial band 39.10–39.13 is the strongest existing content (real
  computations, 4 distinct instances) — needs only sampling + shown work.

## 6. Cert-oracle notes

- `oracles/abstract_algebra.py` re-runs the validator named in every
  `check: finite_*_validator=...` line with the k=v parameters on that line
  (lines 148-153, 257-260). This is the oracle contract the trace must keep
  feeding.
- **KEEP-PARSEABLE**: retain exactly one machine line per leaf in the new
  traces — the `use:`/`check:` lines above should carry the validator-name
  syntax, e.g. `use: lagrange(H,Z_12): 3∣12 ✓` can stay dual-encoded as
  `check: finite_group_validator=lagrange; group=Z_12; subgroup={0,4,8}` IF
  the orchestrator wants zero oracle changes. Cleaner: ORACLE-UPDATE to
  parse the new `use: <validator>(<args>): <instantiated>` shape via
  `trace_dsl.register_op` — one regex change per validator family.
- **NEW-OP**: broken-table axiom audits need a new validator
  (`group_axioms_witness`) that verifies the *claimed witness* refutes, not
  just that axioms fail; CRT lane needs `crt_solve` recomputation; class
  equation needs `class_equation_terms` comparing the answer string's
  partition against conjugacy-class sizes.
- Trap noted from the brief: nothing here may assume the oracle backstops
  arithmetic on lines it does not parse — the `eval:` ledgers must be
  generator-computed (they are, by construction, if implemented from the
  same mathlib calls that produce the answer).
