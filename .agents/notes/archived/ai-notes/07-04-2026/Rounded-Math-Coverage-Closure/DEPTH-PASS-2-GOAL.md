# Rounded Closure Depth Pass 2 Goal Spec

Date: 2026-07-04

## Core Correction

The first rounded-closure implementation moved stages 41-57 from generic placeholders to domain-specific certified atoms. That was necessary, but not enough. The next pass should expand object-family depth while preserving predictable traces.

Do not increase trace wording variety. The trace should stay canonical:

```text
given: family=...; <object surface>
goal: certify <title>
legal_transform: rounded_closure finite_leaf declared
prove_leaf: L_rc rounded_closure family=...
check: rounded_closure data=b64:...
verified_by: L_rc <- rounded_closure
answer: ...
```

Diversity belongs in:

- question templates;
- finite object payloads;
- legal branch families;
- zero/one/empty/full edge cases;
- magnitude borders such as `9/10`, `99/100`, and `999/1000`;
- validator-backed theorem preconditions.

Trace text should not add theorem-story prose, strategy labels, or route metadata.

## Implementation Pattern

For each substage, add 2-4 object-family variants behind the current canonical builder. Prefer a small helper per stage root:

- `_choose_variant(stage, case_name, rng, variants)` or equivalent deterministic helper;
- per-substage builders should return the same payload key already used by the first pass;
- surface tokens must stay compact and machine-like;
- answer forms should stay predictable: integer, exact fraction, small enum, or `rejected:<reason>`.

Each variant must either reuse an existing oracle op or justify one new op. Avoid generic `eq(left,right)` as the only semantic validator except inside assembly after real child checks.

## Verification Gates

Minimum gates for the `/goal` loop:

- `PYTHONPATH=src .venv/bin/python -m compileall -q src/olympiad_data/generators/rounded_closure.py src/olympiad_data/certification/oracles/rounded_closure.py`
- targeted rounded closure tests;
- certification sweep over all advertised problem types for `41-57`;
- `audit_trace_diversity.py --stages 41-57 --samples-per-substage 80`;
- broad audit `--stages 5-57` only after local fixes;
- full non-GPU pytest;
- `git diff --check`.

Report exact command summaries. Do not call CUDA verified unless the CUDA smoke is actually run.

## Phase A: Stages 41-47

These are nearest to training and should be implemented first.

### Stage 41: Combinatorial Object Modeling

`41.1` Bijection and inverse maps.

- Current op: `bijection`.
- Add variants:
  - `shifted_labels`: `domain=[0..n-1]`, `codomain=[100..]`, `map=[[x,x+100],...]`.
  - `permutation_inverse`: `domain=[0..n-1]`, `codomain=[0..n-1]`, `map` is a nontrivial permutation; surface token `map=`.
  - `subset_complement`: encode `k`-subsets by complements in `[0..n-1]`; can reuse `bijection` if payload lists concrete subsets as integer ids, or add `subset_complement_bijection` if validating set-level complements directly.
  - `word_reverse`: fixed-width words mapped to reversed words; reuse `bijection` after enumerating ids for small alphabets.
- New oracle op worth adding: optional `subset_complement_bijection` only if we want set surfaces instead of id surfaces.

`41.2` Involutions and parity pairings.

- Current op: `involution_pairs`.
- Add variants:
  - `mirror_pairing`: pair `i` with `n-1-i`.
  - `toggle_bit`: pair bitstrings by toggling last bit, fixed empty unless length zero.
  - `sign_reversing_weight`: pairs with weights `+1/-1`; existing op checks partition but not weight cancellation.
  - `fixed_center`: odd-cardinality mirror with one fixed point.
- New oracle op worth adding: `signed_involution_cancel` for exact cancellation and fixed-point residue.

`41.3` Encoding and decoding maps.

- Current op: `encoding_count`.
- Add variants:
  - `fixed_base_word`: `alphabet_size`, `length`, `code`.
  - `binary_subset_mask`: subset mask of width `n`, count `2^n`.
  - `stars_bars_weak_composition`: count weak compositions with `parts,total`.
  - `bounded_digit_vector`: digits with per-position bounds.
- New oracle ops worth adding:
  - `weak_composition_count`: `C(total+parts-1,parts-1)`.
  - `bounded_digit_product`: product of per-position bounds.

`41.4` Catalan object models.

- Current op: `catalan`.
- Add variants using same count:
  - `balanced_parentheses`.
  - `dyck_path`.
  - `triangulation`.
  - `binary_tree`.
- Reuse `catalan`; include `model` in payload/surface so question object varies while validator remains closed-form.
- Surface token: `model=..., n=..., catalan_count=...`.

`41.5` Lattice path reflection atoms.

- Current op: `lattice_reflection`.
- Add variants:
  - `ballot_good_paths`: `up>right` style good path count.
  - `diagonal_avoidance`: paths avoiding diagonal after first step.
  - `first_hit_reflection`: explicit `bad` count.
  - `rectangle_boundary`: small `up,right` boundaries including zero.
- New oracle op worth adding: `ballot_count` if using strict ballot formula beyond the current reflected central form.

`41.6` Combinatorial modeling assembly.

- Current checks: `catalan` plus generic `eq`.
- Replace generic assembly with 2-3 real leaves:
  - `bijection + encoding_count`;
  - `involution_pairs + catalan`;
  - `lattice_reflection + catalan`;
  - `encoding_count + weak_composition_count`.
- New oracle op worth adding: `rounded_assembly_dependencies` if we want child-id coverage, but do not add if it only wraps checks without substance.

### Stage 42: Double Counting, Extremal, Pigeonhole

`42.1` Incidence double counting.

- Current op: `incidence_count`.
- Add variants:
  - complete bipartite incidences;
  - block design-lite row/column degrees;
  - graph endpoint incidence with degree list;
  - subset-element incidence `k * C(n,k) = n * C(n-1,k-1)`.
- New oracle op worth adding: `subset_element_incidence` for the binomial identity with exact combinatorial parameters.

`42.2` Graph degree and extremal bounds.

- Current op: `graph_regular_degree`.
- Add variants:
  - regular graph feasibility.
  - handshaking degree sequence.
  - complete graph edge bound.
  - bipartite edge upper bound.
- New oracle ops worth adding:
  - `graph_degree_sequence`: sum degrees equals `2e`, each degree in `[0,n-1]`.
  - `graph_edge_bound`: exact `C(n,2)` or `a*b`.

`42.3` Pigeonhole with residues and intervals.

- Current op: `pigeonhole`.
- Add variants:
  - direct boxes;
  - residue modulo `m`;
  - interval partition by length;
  - subset-size collision.
- Reuse `pigeonhole` with `objects`, `boxes`, `forced`; include `model` and surface tokens `objects=`, `boxes=`, `model=`.

`42.4` Coloring obstruction proofs.

- Current op: `cycle_coloring`.
- Add variants:
  - odd cycle 2-color obstruction.
  - board black/white domino imbalance.
  - path coloring.
  - complete graph `K_n` needs `n` colors.
- New oracle ops worth adding:
  - `checkerboard_domino_obstruction`.
  - `complete_graph_coloring`.

`42.5` Expectation witness arguments.

- Current op: `average_witness`.
- Add variants:
  - finite average max witness;
  - indicator expectation count witness;
  - weighted average witness;
  - complement average witness.
- New oracle op worth adding: `weighted_average_witness`.

`42.6` Extremal construction assembly.

- Current checks: generic `eq` and `nonnegative`.
- Replace with real variants:
  - upper bound plus matching construction count;
  - graph edge bound plus witness graph;
  - pigeonhole lower bound plus residue witness;
  - coloring obstruction plus explicit valid coloring when possible.
- New oracle op worth adding: `extremal_bound_witness` with fields `upper`, `construction`, `attained`.

### Stage 43: Generating Functions and Orbit Counting

`43.1` Generating function products.

- Current op: `coefficient_product`.
- Add variants:
  - two finite polynomials;
  - product of `(1+x+...+x^m)` factors;
  - subset product `(1+x^w)`;
  - bounded multiplicity product.
- Reuse `coefficient_product`.
- Surface token: `factors=..., target_degree=...`.

`43.2` Recurrence from denominator.

- Current op: `recurrence_value`.
- Add variants:
  - Fibonacci-style.
  - arithmetic recurrence.
  - geometric recurrence.
  - second-order with zero coefficient.
- Reuse `recurrence_value`; include `recurrence_kind`.

`43.3` Catalan and ballot extraction.

- Current op: `catalan`.
- Add variants:
  - Catalan closed form.
  - ballot positive paths.
  - central binomial minus reflected bad paths.
  - Narayana-lite only if validator is added.
- New oracle op worth adding: `ballot_count`; avoid Narayana unless exact op added.

`43.4` Burnside fixed-point tables.

- Current op: `burnside_average`.
- Add variants:
  - cycle rotations with supplied fixed counts.
  - bracelet reflection-lite with fixed table.
  - colorings under small cyclic group.
  - trivial action sanity case.
- Reuse `burnside_average`; optional new `burnside_cycle_coloring` verifies `colors ** gcd(n,r)` rather than trusting fixed counts.

`43.5` Partition product ledgers.

- Current op: `partition_count`.
- Add variants:
  - parts up to `m`;
  - exact number of parts;
  - distinct parts;
  - bounded multiplicity.
- New oracle ops worth adding:
  - `partition_count_exact_parts`.
  - `partition_count_distinct`.

`43.6` Generating function assembly.

- Add assembly variants:
  - coefficient plus recurrence;
  - coefficient plus partition;
  - Burnside plus coefficient;
  - ballot plus Catalan.
- Reuse child ops; optional `rounded_assembly_dependencies` only if it checks IDs and required leaves.

### Stage 44: Inequality Theorem Gates

`44.1` Normalization choices.

- Current op: `ineq_normalization_gate`.
- Add variants:
  - sum normalization with positive total;
  - scale normalization with positive scale;
  - product normalization with all positive terms;
  - rejected zero/negative gate only through explicit reject case.
- Reuse existing op. Surface tokens: `normalization=`, `values=`, `total=` or `scale=`.

`44.2` AM-GM legality and equality.

- Current op: `ineq_amgm_gate` for two terms.
- Add variants:
  - two-term unequal;
  - two-term equality;
  - zero term;
  - square substitution terms.
- New oracle op worth adding: `ineq_amgm_n_gate` only if adding 3-4 term AM-GM; otherwise reuse current op.

`44.3` Cauchy and Engel form.

- Current op: `ineq_cauchy_engel_gate`.
- Add variants:
  - two-term Engel;
  - three-term Engel;
  - numerator zero;
  - denominator border values.
- Reuse existing op; it already accepts aligned lists.

`44.4` Jensen and tangent preconditions.

- Current op: `ineq_jensen_tangent_gate` only supports square.
- Add variants:
  - square Jensen with endpoint points;
  - square Jensen with zero weight;
  - tangent contact for square if represented as a checked tangent inequality;
  - reciprocal-positive only if validator added.
- New oracle op worth adding: `ineq_tangent_square_gate`; defer reciprocal unless exact Fraction support is added.

`44.5` Sign-aware denominator gates.

- Current op: `ineq_sign_multiply_gate`.
- Add variants:
  - positive multiplier preserves;
  - negative multiplier flips;
  - denominator encoded as positive reciprocal gate;
  - boundary multiplier `1/-1/10/-10`.
- Reuse current op; avoid zero except reject path.

`44.6` SOS residual verification.

- Current op: `ineq_sos_expansion`.
- Add variants:
  - one square;
  - two squares;
  - zero residual;
  - large coefficient border.
- Reuse current op. Surface token: `residual_coeffs=`.

### Stage 45: Inequality Strategy Assembly

`45.1` Equality ledger first.

- Current op: `ineq_equality_ledger`.
- Add variants:
  - equality attained;
  - equality not attained;
  - boundary candidate;
  - fractional-looking integer pair through scaled values.
- Reuse current op, but consider adding domain fields if excluded-boundary candidates are needed.

`45.2` uvw/pqr symmetric reductions.

- Current op: `ineq_symmetric_invariants`.
- Add variants:
  - all equal;
  - two equal;
  - one zero;
  - border sums.
- Reuse current op. Optional new `symmetric_invariant_realizable` only if moving beyond witness triples.

`45.3` Smoothing pair moves.

- Current op: `ineq_smoothing_pair`.
- Add variants:
  - already equal;
  - integer midpoint;
  - odd sum near-equal pair;
  - pair with zero.
- Reuse current op.

`45.4` Boundary attainment audit.

- Current op: `ineq_boundary_attainment`.
- Add variants:
  - left closed attained;
  - left open approached;
  - right closed attained;
  - right open approached.
- Reuse current op. Surface token: `interval=..., boundary=..., status=...`.

`45.5` Rearrangement and ordering.

- Current op: `ineq_rearrangement_order`.
- Add variants:
  - same order maximum;
  - opposite order minimum;
  - repeated values;
  - zeros included.
- Reuse current op.

`45.6` Inequality proof assembly II.

- Current checks: AM-GM plus equality ledger.
- Add assembly variants:
  - normalization plus AM-GM;
  - Cauchy plus denominator gate;
  - SOS plus equality ledger;
  - rearrangement plus ordering.
- Prefer child checks over new op. Add `rounded_assembly_dependencies` only if checking real leaf IDs.

### Stage 46: Functional Equation Bootstraps

`46.1` Substitution node graphs.

- Current op: `fe_substitution_graph`.
- Add variants:
  - linear chain;
  - fork merging into one node;
  - repeated legal substitution;
  - boundary domains `0..9`, `0..10`.
- Reuse current op.

`46.2` Fixed point and involution bootstraps.

- Current op: `fe_involution_bootstrap`.
- Add variants:
  - mirror involution;
  - identity all fixed;
  - no fixed on even domain;
  - odd domain forced fixed.
- Reuse current op.

`46.3` Injective bootstrapping.

- Current op: `fe_injective_bootstrap`.
- Add variants:
  - shifted embedding;
  - permutation;
  - codomain larger than image;
  - singleton domain.
- Reuse current op.

`46.4` Surjective preimage legality.

- Current op: `fe_surjective_preimage_gate`.
- Add variants:
  - parity map;
  - constant map onto singleton codomain;
  - many-to-one fibers;
  - target with multiple preimages.
- Reuse current op.

`46.5` Idempotent and iteration orbits.

- Current op: `fe_iteration_orbit`.
- Add variants:
  - fixed point start;
  - transient-to-fixed;
  - two-cycle non-idempotent;
  - identity idempotent.
- Current oracle stops only at fixed points and does not handle cycles well. New op worth adding: `fe_iteration_eventual_cycle` with `tail`, `cycle`, and `idempotent`.

`46.6` FE dependency assembly.

- Add assembly variants:
  - injective plus substitution graph;
  - surjective plus preimage gate;
  - involution plus fixed-point conclusion;
  - iteration plus property check.
- Prefer child checks. Optional `fe_dependency_assembly` only if it enforces leaf dependencies.

### Stage 47: FE Classification and Rejection

`47.1` Finite additive FE classification.

- Current op: `fe_finite_additive_classification`.
- Add variants:
  - zero homomorphism;
  - identity generator;
  - nontrivial multiplier;
  - modulus borders `10/12`.
- Reuse current op.

`47.2` Finite multiplicative FE classification.

- Current op: `fe_finite_multiplicative_classification`.
- Add variants:
  - identity map;
  - zero map if law and zero/one fields are consistent;
  - projection-like idempotent on small rings only if valid;
  - modulus with zero divisors.
- Reuse current op after verifying generated tables satisfy the law.

`47.3` Periodicity from competing substitutions.

- Current op: `fe_period_compatibility`.
- Add variants:
  - compatible same period;
  - compatible period divisor;
  - incompatible pair;
  - gcd-forced period.
- Current op only checks compatibility flag. New op worth adding: `fe_period_gcd_conclusion` with expected `gcd_period`.

`47.4` Contradictory substitution paths.

- Current op: `fe_substitution_contradiction`.
- Add variants:
  - two different legal paths to same target;
  - equal paths rejected;
  - zero value contradiction;
  - boundary labels.
- Reuse current op for contradiction. Add separate valid non-contradiction only if a new op supports it.

`47.5` Parameterized FE branches.

- Current op: `fe_parameter_branch_cover`.
- Add variants:
  - sign split;
  - parity split;
  - residue split mod 3;
  - singleton boundary branch.
- Reuse current op.

`47.6` Finite table rejection.

- Current op: `fe_table_rejection` supports `missing_input` and `empty_domain`.
- Add variants:
  - missing input;
  - output outside codomain;
  - duplicate where injective claimed;
  - equation violation.
- New oracle op worth adding: extend `fe_table_rejection` reasons to `outside_codomain`, `duplicate_output`, and `equation_violation`.

## Phase B: Stages 48-51

Prioritize after 41-47.

- Geometry stages 48-49 should add object variants around cyclic predicates, tangent/secant, parallel helpers, directed angles, midpoint/centroid, complex rotations, inversion, barycentric mass, roots of unity, and homothety.
- Reuse current geometry ops where possible.
- Add only high-value ops:
  - `geo_barycentric_external_ratio` if orientation/sign matters;
  - `geo_transform_assembly` only if dependency IDs are checked.
- Number theory stages 50-51 should add variants around LTE, multiplicative order, Fermat/Euler/Wilson, modulus selection, quadratic residue tables, divisor ledgers, non-coprime CRT, descent, Vieta jumping, multiplicative function merge, and Pell recurrence.
- Reuse current NT ops. Add high-value ops only where branch legality is not already checked.

## Phase C: Stages 52-57

Implement after geometry/NT unless training reaches these first.

- Stage 52 analysis: add multiple sequence, epsilon-delta, continuity, sup/inf, and series object families.
- Stage 53 probability/stats: add Bayes odds, independence/disjointness, variance/covariance, support boundary, interval mechanics, and CLT-standardization variants.
- Stage 54 linear algebra: add matrix families for rank-nullity, diagonalization, projection, definiteness, change of basis, and factorization.
- Stage 55 algorithms: add recurrence induction, reachability, topo order, shortest path, DP, and DFA variants.
- Stage 56 abstract algebra: add group action, Sylow constraints, product/quotient, ideal quotient, finite field, and irreducibility variants.
- Stage 57 formal atoms: add statement decomposition, rewrite chains, induction skeletons, case partitions, theorem preconditions, counterexample rejection, and Lean-friendly normal forms.

Keep Stage 57 labeled as Lean-friendly unless Lean kernel artifacts are actually produced and checked.

## Test Additions

Add second-pass tests that decode payloads and sample many seeds per stage:

- assert each substage emits at least 2 expected `kind`/`model` variants over 64 seeds, except where a substage intentionally has one canonical mathematical family;
- assert trace operation sequence remains unchanged;
- assert forbidden trace metadata remains absent;
- assert every generated variant certifies under `olympiad_certified`;
- add semantic tamper tests for new oracle ops, not just corrupt-base64 tests.

Do not use trace text entropy as the goal. A low trace signature count is acceptable when payload object coverage is high.

