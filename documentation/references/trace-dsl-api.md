# Trace DSL API Reference

API and catalog reference for scratchpad content. Architecture overview: [Trace DSL architecture](trace-dsl-architecture.md). Design history: [Teens grammar proposal](../../.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/trace-grammar-proposal.md).

## Structure tokens (envelope)

From `src/olympiad_data/core/tokens.py`:

| Token | Name | Role |
|-------|------|------|
| `` `<|S|>` `` | scratch_start | Begin reasoning block |
| `` `<|/S|>` `` | scratch_end | End reasoning block |
| `` `<|A|>` `` | answer_start | Begin answer |
| `` `<|/A|>` `` | answer_end | End answer |
| `` `<|0|>` `` … `` `<|9|>` `` | step markers | Index steps; **wrap modulo 10** |
| `` `<|pad|>` `` | padding | Batch padding |
| `` `<|eos|>` `` | end of sequence | Sequence terminator |
| `` `<|mask|>` `` | mask | Training mask token |

Constants:

- `MAX_STEPS = 40` — formatter ceiling
- `STEP_TOKEN_COUNT = 10` — distinct step token labels before wrap

## ReasoningStep

`src/olympiad_data/core/types.py`:

```python
@dataclass(frozen=True)
class ReasoningStep:
    content: str              # training-facing line (required)
    operation: str | None     # optional op label (Stage 5, Teens)
    justification: str | None # optional theorem / rule ref
```

Teens builder emits `content=f"{op}: {payload}"` and `operation=op`.

## Teens Trace builder (stages 12+)

Module: `src/olympiad_data/generators/trace_dsl.py`

### Constructor

```python
Trace(
    question: str,           # final question text — defines grounded literals
    *,
    extra_literals=(),       # non-numeric grounded values from question
    max_lines=10,            # default budget; up to 40 for proof bands
    strict_grounding=False,  # require computed literals, not just displayed
)
```

Build the question **before** the trace so groundedness checks against what the model sees.

### Chain methods

| Method | Op | Notes |
|--------|-----|-------|
| `given(payload)` | `given:` | First line must be `given` |
| `goal(payload)` | `goal:` | Exactly one, within first three lines |
| `route(tactic)` | `route:` | Method selection |
| `sub(payload)` | `sub:` | Requires relational symbol in payload |
| `rw(payload)` | `rw:` | Rewrite |
| `eval(payload)` | `eval:` | Evaluation step |
| `use(theorem, instance)` | `use:` | Theorem application |
| `gate(payload, cites=())` | `gate:` | Gated step with optional citations |
| `fact(label, payload, just=None)` | `fact:` | Labeled fact; label like `F1`, `P0` |
| `case(payload)` | `case:` | Case split |
| `inv(payload)` | `inv:` | Invariant |
| `wit(payload)` | `wit:` | Witness |
| `gap(payload)` | `gap:` | Gap / obligation |
| `eq_iff(payload)` | `eq_iff:` | Iff chain |
| `qed(payload)` | `qed:` | Proof closure (alternative to check) |
| `check(payload)` | `check:` | Verification step |
| `answer(payload)` | `answer:` | Last line must be `answer` |
| `atom(op, payload, …)` | any registered op | Generic append |

### build() invariants

`build()` raises `TraceError` if:

- Fewer than 3 lines (need given, goal, answer minimum)
- More than `max_lines`
- First line is not `given:`
- Not exactly one `goal:` within the first three lines
- Last line is not `answer:`
- No `check:` or `qed:` line
- Ungrounded literals introduced without derivation
- Orphan `fact:` (declared but never cited)
- Prose runs (4+ consecutive English words in payload)

Returns `tuple[ReasoningStep, ...]`.

### register_op

```python
register_op(name: str, validator: PayloadValidator = _no_constraint)
```

- Name must match `snake_case` (`[a-z][a-z0-9_]*`)
- Used for proof-band surfaces (`normalize:`, `descent_step:`, …) without editing core `_OPS`

### Teens core ops (`_OPS` registry)

Registered at import in `generators/trace_dsl.py` (includes proof-band extensions):

`answer`, `assemble`, `assume`, `base_case`, `bound`, `branch_exhaustive`, `case`, `check`, `choice`, `choose_modulus`, `claim`, `construct`, `contra`, `depends_on`, `derive_property`, `descent_step`, `eq_iff`, `eval`, `fact`, `fix`, `gap`, `gate`, `given`, `goal`, `ind_hyp`, `ind_step`, `induct_on`, `inv`, `jump`, `lemma`, `normalize`, `prove_leaf`, `qed`, `reject`, `route`, `rw`, `sub`, `use`, `valuation`, `verified_by`, `wit`

Ops with `_needs_relation` validator require a relational/verification symbol in the payload (`=`, `→`, `≥`, `\ge`, etc.).

## Stage 5 TraceOp

Module: `src/olympiad_data/traces/dsl.py` — used with `TraceStep` and `traces/stage5.py`.

| Op | Typical use |
|----|-------------|
| `restate` | Restate original equation |
| `bind` | Bind variable |
| `formula` | State formula |
| `substitute` | Substitute value |
| `normalize_sign` | Sign normalization |
| `distribute_rule` | Distribution rule |
| `distribute_compute` | Distribution compute |
| `move_terms` | Move terms across `=` |
| `combine` | Combine like terms |
| `isolate` | Isolate variable |
| `multiply_reciprocal` | Multiply by reciprocal |
| `scale_decimal` | Decimal scaling |
| `square`, `power` | Exponentiation steps |
| `multiply`, `divide`, `add`, `subtract` | Arithmetic |
| `compare` | Comparison |
| `constraint`, `solve_constraint` | Constraint handling |
| `result` | Final isolated value |
| `check`, `check_symbolic` | Substitute-back verification |

`TraceStep` carries `content` (training line), `equation` (verifier structure), optional `check_equation` / `candidate`.

## Strategy DSL prefixes

Accept-list for `verify_strategy_trace` — `src/olympiad_data/traces/strategy.py` `STRATEGY_DSL_PREFIXES`.

Includes legacy tactic prefixes **plus** Teens core ops (additive merge 2026-07-19) and proof verbs (2026-07-26):

`given`, `goal`, `signals`, `recognize`, `choose_substitution`, `rewrite`, `factor`, `case`, `bound`, `equality_case`, `reduce_to`, `check_endpoint`, `substitute`, `compare`, `derive_property`, `branch`, `verify_solution`, `model_as`, `count_total`, `subtract_bad`, `bijection`, `invariant`, `recurrence_state`, `check_overcount`, `choose_modulus`, `normalize`, `valuation`, `descent_step`, `jump`, `construct`, `reject`, `choice`, `choose_strategy`, `first_move`, `check_fit`, `claim`, `compute`, `lemma`, `depends_on`, `prove_leaf`, `verified_by`, `formal_artifact`, `domain`, `codomain`, `constraints`, `legal_transform`, `precondition_check`, `use_property`, `use_theorem`, `theorem`, `apply_theorem`, `branch_exhaustive`, `dependency`, `construction_witness`, `equality_attainable`, `excluded_cases`, `assemble`, `strategy`, `subgoal`, `execute`, `check`, `conclude`, `answer`, `route`, `use`, `sub`, `rw`, `eval`, `gate`, `fact`, `inv`, `wit`, `gap`, `eq_iff`, `qed`, `assume`, `contra`, `fix`, `induct_on`, `base_case`, `ind_hyp`, `ind_step`

Lines must use `prefix: payload` form (trailing colon on prefix when parsing).

## Geometry DSL prefixes

`src/olympiad_data/traces/geometry.py` `GEOMETRY_DSL_PREFIXES`:

`given`, `goal`, `use`, `fact`, `equation`, `substitute`, `solve`, `check`

Required proof-state core: `given:`, `goal:`, `use:`.

## IR render surface

`src/olympiad_data/ir/render.py` — arithmetic IR lines:

| Line | Meaning |
|------|---------|
| `given:` | Input facts from problem |
| `derive:` | Derived relation |
| `goal:` | Query target |
| (bare) | Compute step |
| `answer:` | Final answer |

Certified via `ir.validators.certify_ir`, not strategy verifier.

## Notation contract

| Source | Rule |
|--------|------|
| `generators/trace_notation.py` | `MINUS` = U+2212 in traces; `num()`, `signed()`, `paren()` helpers |
| `core/symbol_spin.py` `SCRATCH_*` | Fixed scratch symbols; **no spin in traces** |
| `generators/CLAUDE.md` | UTF‑8 symbol > LaTeX command > never bare English (`gcd` → `\gcd`) |

Grader folds dash variants via `core/text_norm.py::fold_dashes`.

## Scratchpad rules (summary)

From `generators/CLAUDE.md`:

1. Pure math notation only — no English words in traces
2. One transformation per line — no magic jumps
3. Questions spin; traces stay canonical
4. Commutative coverage where applicable (operand order variants)

## Related modules

| Module | Role |
|--------|------|
| `generators/trace_dsl.py` | Teens `Trace` builder |
| `traces/dsl.py` | Stage 5 `TraceOp`, `TraceStep` |
| `traces/strategy.py` | Strategy prefix validation |
| `traces/geometry.py` | Geometry prefix validation |
| `traces/computational.py` | Computational band validation |
| `ir/render.py` | IR → trace lines |
| `ir/proof/CLAUDE.md` | Proof IR status (typed backend, not new surface) |

## Example (Teens)

```python
from olympiad_data.generators.trace_dsl import Trace

question = "Find the value of $3x + 7$ when $x = 5$."
steps = (
    Trace(question)
    .given("x = 5")
    .goal("3x + 7")
    .route("direct_substitution")
    .eval("3(5) + 7 = 22")
    .check("3(5) + 7 = 22 ✓")
    .answer("22")
    .build()
)
```

Formatted output shape:

Find the value of $3x + 7$ when $x = 5$.  
`` `<|S|>` ``  
`` `<|0|>` `` given: x = 5  
`` `<|1|>` `` goal: 3x + 7  
`` `<|2|>` `` route: direct_substitution  
`` `<|3|>` `` eval: 3(5) + 7 = 22  
`` `<|4|>` `` check: 3(5) + 7 = 22 ✓  
`` `<|5|>` `` answer: 22  
`` `<|/S|>` ``  
`` `<|A|>` ``  
22  
`` `<|/A|>` ``
