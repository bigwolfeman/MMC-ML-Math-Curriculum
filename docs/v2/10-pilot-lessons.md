# V2 pilot lesson definitions

Status: specified, generators and Lean adapters not implemented

## Common construction contract

These sixteen lessons fix the scope of the bounded pilot. Their IDs match
[spec-profile.yaml](spec-profile.yaml). The eight primary changed-target IDs are
listed there. All listed ranges are inclusive. Draw discrete choices uniformly
unless a branch mixture below states otherwise. Store the resolved ranges and
mixtures in real Hydra lesson YAML before building data; they may not be
hardcoded into generator constructors.

Each setup visibly names its method, evaluation order and symbolic or Lean
output format. Use the named deterministic procedure below. No renderer or
sampler can choose another proof. Inputs are sampled before setup freeze.
All arithmetic targets predict the result, not a calculator request. Formal
proofs use the restricted Lean view and A06 completion. A legality/repair task
has its own typed diagnostic target and is not scored as a theorem proof.

Use 70% training, 15% development and 15% reserved internal-test task-group
assignments by stable hash. Keep multiple method/output views of one task in
the same split. The pilot development sample is a fixed stratified subset of
its development partition. It is distinct from the full release's locked
structural holdout. A finite family lacking enough distinct groups must expand
under a recorded pre-run plan amendment; it cannot fill the count by renaming
symbols or repeating paraphrases.

For families with several mathematical branches, allocate evaluation examples
by the stated percentages, taking floors then distributing remaining examples
in listed branch order. Publish exact unique-task and unique-shape counts.
Uniform numeric draws do not establish structural diversity. Construction
rejections and context rejections are reported by branch; they may not silently
alter the frozen evaluation mixture.

## Pilot inventory

| ID suffix after `pilot.` | Typed inputs and distribution | Canonical procedure, target and checker |
|---|---|---|
| `arithmetic.add` | Integers a,b in 10..999. Equal draw shares for no carry and at least one carry, conditional on the predicate. | Decimal column addition from units to highest place; display the carry state then result in the inherited convention. Integer answer; exact column and result checker. |
| `fractions.euclid` | Coprime positive u,v in 1..97 with u≠v; scale k in 2..9; numerator ku, denominator kv. | Begin with max numerator/denominator, perform Euclidean remainders to zero, divide both original terms by GCD, retain original numerator/denominator orientation. Reduced rational answer; exact checker. |
| `algebra.substitution` | a in -12..12 excluding zero, b in -30..30, x in -20..20. | For ax+b, substitute x, multiply, then add. Show signed operands. Integer answer; exact expression checker. |
| `algebra.cancellation_conditions` | Reals instantiated by integer a,x,y in -20..20. Half a=0 with x≠y; half a≠0 with y=x. Both satisfy ax=ay. | Check the proposed cancellation using the nonzero condition first. If legal, show cancellation and equality; otherwise return the negated failed condition. Typed legality plus next equation; exact checker, distinct from proof completion. |
| `algebra.inequality_sign` | x in -20..10, positive d in 1..10, y=x+d. Multiplier a from -9..9 in three equal sign strata. | Given x<y, multiply both sides by a. Check sign in positive, negative, zero order; return the correct relation between ax and ay, computing left product then right. Typed relation; exact checker. |
| `number_theory.modular_inverse` | m in 3..257, a in 1..m-1. Half coprime and half non-coprime pairs, conditional uniform. | Extended Euclid beginning with m,a; update remainder and coefficient pairs in fixed order. If gcd=1, reduce the coefficient of a into 0..m-1 and check its product residue. Otherwise return gcd witness for no inverse. Typed inverse/rejection; exact checker. |
| `linear_algebra.least_squares` | Three t entries in -5..5 and y entries in -9..9. 70% t not all equal, 30% t all equal. | Compute n, Σt, Σt², Σy, Σty in that order with explicit products; form normal equations, compute determinant, then Cramer's numerators and reduce. At determinant zero return non-uniqueness. Rational pair/rejection; independent exact linear solver checker. |
| `probability.total_expectation` | Denominator d in 2..31; k in 1..d-1; branch masses k/d and (d-k)/d; conditional expectations e1,e2 in -20..20. | State the partition, check mass sum, compute first weighted expectation, second, then sum and reduce. Rational answer; exact probability/expression checker. |
| `proof.residue_cases` | Integer polynomial P of degree 1..3, coefficients in -5..5 with leading coefficient nonzero; m in 2..5. | Given P and m, compute its residue image in ascending r=0..m-1, sort the distinct image, then prove all integer values lie in it using the specified residue partition. Computation portion predicts values; Lean checks residue exhaustion and the fixed universal statement. |
| `proof.minimal_counterexample` | Natural lower bound l in 2..20 and affine property P(n): c*n+d≥c*l+d, with c in 1..12,d in 0..30. Assume a nonempty counterexample set and its least m. | Prove the property by the explicitly prescribed least-counterexample argument: base at l; from failure get m>l, set a=m-1, derive l≤a<m, use minimality for P(a), then the stated affine successor identity to derive P(m) and contradict failure. Fixed Lean theorem proof with real scoped minimality obligations. |
| `proof.induction` | Naturals a in 1..97, d in 0..97, sequence S(0)=0 and S(n+1)=S(n)+a+d*n. | Prove the doubled closed form 2*S(n)=2*a*n+d*n*(n-1), by induction on n from zero. Base, introduce hypothesis, rewrite recurrence, substitute hypothesis, apply the explicitly named successor polynomial identity, close. Lean proof; no numerical evaluation suffix earns proof credit. |
| `proof.nested_scope` | Real equality chains length 3..6 over expressions c_i*x+d_i with c_i in 1..12,d_i in -20..20. Partition equality assumptions into nested implication blocks of depth 2..3; all endpoints and block order are visible. Require the equality assumptions to have a common real solution, checked by exact linear constraints. | Introduce the outer then inner assumptions in order, compose adjacent equalities left to right by transitivity, discharge implication blocks inside out. Lean proof. Vary the actual dependency chain and expression/task groups; mere binder renaming does not create another task. |
| `proof.existential_witness` | Naturals a,b in 0..2000, c in 1..4000. Given a scoped equality h: a+b=c, with valid triples sampled by drawing a,b then c=a+b in 1..4000. A second equal-weight branch supplies h: a=c+b, with c in 1..2000, b in 0..2000 and a=c+b. | Prove existence of n with n equal to the specified sum and n=c, or with n=c+b and n=a, according to the visible target. Supply that sum as witness, close reflexive equality, then use the given equality. Lean proof. Operand order and branch are explicit; the lesson teaches witness binding and premise use, not mental addition. |
| `repair.first_invalid_rewrite` | Linear rational expressions a*x+b with nonzero a in -9..9, b in -20..20, x in -20..20. Generate a canonical substitution/multiply/add trace, then corrupt exactly one of those three results by nonzero delta in -3..3. Corruption position uniformly selected. | Show the faulty prefix in the question. Check links in order, identify the first invalid equality, recompute that link and all following dependent values using the stated original order. Typed error location plus repaired numeric trace; exact checker. Wrong supplied lines remain visibly labelled proposals. |
| `composition.shared_intermediate` | Rational expression u=a*x+b and z=c*u+d*u+e, with a,c,d in -9..9 excluding zero, b,e in -20..20, x in -20..20. Equal shares of fan-out sum and nested variant z=c*(d*u+e). | Compute u once, then the explicitly given dependency graph in left-to-right topological order. Preserve reference sharing, compute products and sums, reduce rational result. Exact graph checker. Graph variant is visible; no hidden route. |
| `composition.geometry_determinant` | Integer A,B,C coordinates in -9..9, A≠B. Half collinear and half noncollinear, conditional on exact determinant. | Use the stated oriented determinant formula; compute coordinate differences in order, two products, final difference, then zero/nonzero. Typed determinant and collinearity result; exact arithmetic plus the fixed geometry rule. |

## Formal rule policy

The formal lessons use explicit theorem instances and controlled rewrites.
They may use pre-proved arithmetic support identities for the algebra already
mastered by their prerequisite lessons. For induction, this is the displayed
successor polynomial identity. For minimal counterexample, it is the displayed
affine successor identity and ordered arithmetic implication. These identities
are fixed in the setup contract and the allowed theorem inventory; the policy
cannot replace the whole target proof with one automation tactic.

P02 must formalize and kernel-check the support lemmas and canonical proof
skeleton before admission. A false formal statement, unsupported lemma or target
that exceeds the context profile blocks that lesson. No offline `verified`
status can replace it. General automation stays disabled except explicitly
registered finite numeral/residue verification inside these fixed support rules.
Its role is logged as checking, not credited as model arithmetic.

For the residue-image lesson, the computed image is a policy output, not a hidden
answer printed into its original input. A composed execution first checks the
image, then opens the formal proof subtask with that admitted result as visible
context. The canonical two-phase procedure is fixed by the original setup.
The proof phase cannot repair an incorrect image silently. Whole-task success
requires both phases. Each focused model call must fit the declared context.

## Sampling and implementation freeze

The high-level ranges, branches, mathematical statements and procedures above
are fixed for the planned pilot. P01 resolves them into strict Hydra configs,
exact atom IDs, question renderers and support-lemma names before baseline.
That resolution may not change mathematical difficulty or success semantics.
Any such change requires a dated Method amendment before observing results,
and new predictions if the change affects a prediction.

The source checkpoint may already know some lessons and may initially fail all
new Lean targets. The 2-million-token candidate budget is a bounded feasibility
screen. Failure is not proof that the inherited checkpoint is unsuitable. Record
whether the limit was execution, format, retention, coverage or exposure, then
write a new planned experiment if further work is warranted.
