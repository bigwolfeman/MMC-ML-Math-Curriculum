# V2 curriculum and coverage

Status: specified, implementation not started

## C01: curriculum unit

An atom is a reusable mathematical transition with a domain, preconditions and
effect. A lesson is an explicit setup family that teaches an atom or a prescribed
composition. A stage is scheduling metadata. A stage name or a new prefix does
not establish another mathematical skill.

Every lesson definition specifies atom IDs, prerequisites, typed input space,
method instruction, traversal/case order, canonical expansion level, answer
contract, verifier, rejection branches, split keys and context requirement.
All generator parameters belong in Hydra YAML, including numeric ranges,
branch probabilities, matrix dimensions and fixed construction constants.
Do not leave mathematical hyperparameters inside Python constructors.

Build upon the fifteen domain inventories in `configs/atoms/`. Each atom must
have one owning implementation. Several lessons may teach its use in different
contexts. Share exact arithmetic, normalization, serialization and scope logic
through common modules; do not copy them into each generator.

## C02: instructional progression

| Level | Supervised setup | Required capability |
|---|---|---|
| L0 | State the representation or arithmetic operation | Parse values and execute elementary arithmetic with signs and place value |
| L1 | Name one operation and its target occurrence | Produce the checked next state or value |
| L2 | Specify the operation and precondition-check order | Apply it legally, derive the condition or return the canonical rejection |
| L3 | Specify an ordered short composition | Propagate values and assumptions through dependent operations |
| L4 | Specify nested cases, binders or an induction/descent procedure | Maintain scope and discharge the prescribed obligations |
| L5 | Specify a cross-domain composition and interfaces | Transfer intermediate results without losing types or conditions |

Each level still satisfies R01. Different methods, expansion depths or case
orders require different visible setups. A bare "solve" prompt with hidden
selection among methods is not an L3 lesson. Stochastic exploration is an RL
activity after the execution curriculum, not another supervised level.

Use finite setup grammars to compose mastered atoms. Vary dependency sharing,
expression nesting, number representation, valid domains and failure branches.
Changes must be mathematically meaningful and visible. Group related instances
before split assignment. Do not generate task graphs from locked evaluation
examples, and do not mistake one million coefficient draws for one million
structures.

Keep local demonstrations compact. Expand arithmetic that the lesson teaches;
allow a deterministic macro only after its prerequisites pass and the setup
fixes that expansion level. A macro must have checked expansion semantics.
For an unfamiliar operation, a bare successful output is not a teaching trace.
Mastery changes which explicit setup/expansion level is sampled. It never changes
the target for a frozen setup. Each distinct expansion level has a declared
visible instruction, even when several levels share one owning atom.

## C03: proof balance

There is no fixed quota of proof-labelled rows. Allocation follows the atom
inventory, prerequisite graph, learning deficits and retention measurements.
The mathematical work determines the task type:

- Calculation uses exact computational targets and result checking.
- A formal proof uses actual proof obligations and kernel completion.
- A representation task can normalize a statement, but earns representation
  capability credit only. It does not count as proving that statement.
- A deterministic repair identifies and repairs a specified failed operation.

For 25.11, replace numerical decoration on the least-counterexample narrative
with scoped obligations and their prescribed composition. For 34.16, split
induction proof completion from closed-form evaluation. For 24.6, keep residue
case arithmetic and check the complete universal proof. For 83.2, preserve the
repaired sums, Cramer's-rule links and singular rejection branch. For 29.x,
retire status-copy fixtures from mathematical training.

These are target dispositions. No family is declared migrated by this document.

## C04: complete domain responsibility map

The map covers major bands 0 through 85. It assigns mathematical responsibility,
not a claim that every underlying lane has been audited. The migration register
in C05 must enumerate each nested stage, generator and reachable lane.

| Bands | V2 responsibility and disposition |
|---|---|
| 0-1 | Retain necessary format/numeric-prior material; enforce exact token identity. No format-only success counts as arithmetic. |
| 2 | Retain arithmetic, carries, borrows, signs, partial products and ordered mixed operations. Fix traversal conventions explicitly. |
| 3-4 | Retain fractions and decimals, common denominators, Euclid, reciprocal and shift/restore. Preserve exact values and nonzero conditions. |
| 5-6 | Retain and repair algebraic substitution, distribution, collection, equation transformations and systems. Track equivalence and domain restrictions. |
| 7-8 | Retain algebra/number-theory bridges with named methods, modular conventions and theorem preconditions. |
| 9-11 | Retain geometry computations and migrate geometric proofs to typed incidence, angle, ratio and nondegeneracy obligations. Coordinate arithmetic alone does not cover synthetic geometry. |
| 12-16 | Retain specified algebra, inequality, functional-equation, combinatorics and number-theory methods. Repair omitted transitions and shortcut targets. |
| 17 | Teach legality or execution of a stated first move in pretraining. Move under-specified method choice to RL. |
| 18-23 | Migrate formal atoms and domain assemblies to checked transitions. Merge duplicate owning implementations while retaining meaningful contexts. |
| 24-28 | Preserve scoped proof skills, contradiction, descent, geometry and multi-lemma assembly. Replace ceremony and answer-copy objectives with real proof obligations. |
| 29 | Retire mathematical credit for offline status fixtures. Keep useful artifacts as infrastructure fixtures or replace them with actual proof replay tasks. |
| 30 | Retain prescribed IMO-lite compositions with structural holdouts. Under-specified solution selection belongs to RL. |
| 31 | Retain finite probability/statistics with support, independence and nonzero conditioning conditions when required. |
| 32-33 | Retain matrix computation and linear concepts. Specify dimensions, coefficient field, pivot selection and rank conditions. |
| 34 | Retain Boolean/quantifier/proof operations. Give induction and contradiction genuine proof-success criteria. |
| 35 | Retain graph/set/relation operations with explicit vertex traversal and tie-breaking. |
| 36-37 | Retain calculus/analysis and information/ML math computations. Expose domains, differentiation variables, normalization and approximation policies. |
| 38-40 | Retain group/ring/field operations and algebraic proofs. Distinguish finite computation from general laws; preserve field and invertibility conditions. |
| 41-43 | Retain combinatorial modeling, counting, generating functions and orbit operations. Check multiplicities and the conditions of each counting rule. |
| 44-45 | Retain specified inequality and smoothing operations with equality cases and sign conditions. Free method choice belongs to RL. |
| 46-47 | Retain functional-equation dependency chains and prescribed classifications. Candidate verification alone does not prove completeness. |
| 48-49 | Retain geometric constructions and transformations with existence, uniqueness where needed, and image-binding obligations. |
| 50-51 | Retain named number-theory operations and prescribed proof compositions. Keep selection in RL. |
| 52-56 | Preserve analysis proofs, probability identities, linear proofs, discrete invariants and abstract algebra. Replace finite examples presented as universal evidence. |
| 57 | Keep retired from scheduling. Reuse donor rules through their owners in the proof bands. |
| 58-62 | Retain checked geometry, inequality, functional-equation, combinatorial and mixed compositions. Bind every intermediate certificate to the actual goal. |
| 63-64 | Retain radian/trigonometric and surface operations. Specify chart, metric and exact versus approximate semantics. |
| 65-68 | Retain optimization, convexity, constraints/duality and discrete optimization. Separate feasibility, stationarity, local optimality and global optimality. |
| 69-70 | Retain loss geometry and sequential updates with explicit initial state, update rule, step size and stopping convention. |
| 71-73 | Retain sequence/function analysis and complex methods with checked witnesses and domain restrictions. Replace supplied-answer endpoints. |
| 74-75 | Retain algorithm and automaton transitions. Distinguish executing one instance from proving algorithm correctness. |
| 76-77 | Retain differential-equation and numerical-method operations with initial conditions, discretization, error and rounding contracts. |
| 78-80 | Retain information theory, dimensional modeling and probability/measure tasks. Finite approximation is not a general measure theorem. |
| 81-82 | Retain finite topology and structure-map operations where executable; formalize general proof obligations. Unsupported backends remain visible blockers. |
| 83-84 | Retain cross-domain compositions and verification tasks only with checked participating atoms and interfaces. Preserve repaired arithmetic chains. |
| 85 | Keep the separate NL-curriculum migration. Preserve certified source material under the existing policy; do not reinsert the deprecated band into the main stage schedule. |

## C05: required migration register

P01 exports the actual registry and scheduling inputs. It must traverse nested
stage IDs and every registered generator, not synthesized `major.minor` ranges
or only the first generator of each stage. Each generator declares its reachable
lanes; sampled lane discovery alone cannot certify completeness.

Each register row contains legacy stage, registry name, lane, source path,
scheduled/reachable status, disposition, rationale, successor lesson, atom IDs,
prerequisites, domain, procedure instruction, ordering policy, output type,
backend, scope/expansion limits, context profile, split policy, acceptance IDs,
implementation status and evidence paths.

Dispositions are `retain`, `repair`, `replace` and `retire`. Implementation
statuses are `specified`, `implemented`, `measured_pass`, `measured_fail` and
`blocked`. A retired row requires an explicit reason and successor or declared
removed objective. An unsupported theorem is blocked, not quietly retired.

Report coverage by atom, domain, composition family, scope depth and branch.
Report unreachable and retired entries separately. The full release requires
every in-scope row to have an implemented successor with passing evidence.
A pilot uses a declared subset and reports that subset in its name and results.

## C06: scheduling and retention

Topologically order lessons by prerequisites, then by declared domain priority
and stable lesson ID. Use token exposure and mastery, not historical V1 stage
numbers alone. Keep 70% current focus and 30% compatible retention replay as
the initial inherited scheduling proposal. These are configuration values,
not a measured optimum for V2.

Retention draws across all previously learned domains, including topics later
than the current retraining stage. All replay records use the V2 canonical
contract or an unchanged compatible target. Never mix conflicting V1 and V2
traces for the same visible setup. Retaining capability does not require keeping
an incorrect old trace.

A retained lesson can graduate quickly through new passing evaluations. It
cannot inherit its old completion counters. A changed or new lesson receives
its configured minimum fresh exposure before graduation. Formal and numeric
lessons use their own success metrics. The thresholds and exposure accounting
are owned by [the acceptance specification](06-evaluation-and-acceptance.md).
