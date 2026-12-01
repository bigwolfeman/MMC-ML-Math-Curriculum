# Atom Inventory Schema

An **atom** is one reusable mathematical action: a rule, identity, theorem-application,
or transformation that a trace can invoke as a single `route:` / rewrite step.

## Why this file exists

Two consumers:

1. **Curriculum gap-finding.** The inventory is the target list; `covered_by` is
   measured against the tree. Anything with `status: gap` is curriculum to build.
2. **The RL action space.** Under the AlphaZero-style plan, RL explores by
   recombining atoms the policy can already emit. An atom absent from pretraining
   is not a *weak* action — it is an action that does not exist, and RL cannot
   explore into it. This file is the manifest of what the policy is able to reach for.

## Hard rule: coverage is measured from source, never from stage names

Stage titles lie. Verified case: **36.4 is titled "Product and Chain Rule"** but
`calculus_foundations.py:168 _b_product` emits `route("product_rule")` and the single
identity `(fg)′=f′g+fg′`. The chain rule is not implemented anywhere.

Therefore every `covered_by` entry MUST cite `file.py:line` in `evidence`. If you did
not open the builder, the status is `unverified`, not `covered`.

## File layout

One YAML per domain at `configs/atoms/<domain>.yaml`.

```yaml
domain: calculus
version: 1
maintainer_notes: >
  Free-text. Scope of this domain, boundaries with neighbouring domains,
  anything the next reader needs.

atoms:
  - id: calc.diff.chain_rule          # <domain>.<group>.<snake_name>, globally unique
    name: Chain rule
    statement: "(f∘g)′(x) = f′(g(x))·g′(x)"
    tier: core                        # see tiers below
    why: >
      Gate for implicit differentiation, related rates, u-substitution (its inverse),
      and every composed-function derivative. Without it the differentiation action
      space is closed under products only.
    prereqs: [calc.diff.power_rule]   # atom ids; forms the action DAG
    status: title_only                # see statuses below
    covered_by: []                    # stage ids that actually emit this atom
    evidence: >
      calculus_foundations.py:168 `_b_product` — route("product_rule"), operands are
      polynomials via _rand_poly, no composition. Stage 36.4's title claims the atom;
      the builder does not implement it.
    notes: >
      Optional. Design hints, trap warnings, token-budget concerns.
```

## `tier`

| tier | meaning |
|---|---|
| `core` | Needed for basic competence in the domain. A general 1-4B assistant is expected to have it. |
| `competition` | Load-bearing for AIME / IMO / Putnam. May be rare in ordinary use. |
| `advanced` | Frontier-math reach. Build only if cheap or if it unlocks a cluster. |

Tier drives build order, not importance — a `core` gap is more urgent than an
`advanced` gap even when the advanced one is more interesting.

## `status`

| status | meaning |
|---|---|
| `covered` | A builder emits this atom as an explicit step. `evidence` cites the file:line. |
| `partial` | Emitted, but a restricted case only (e.g. polynomial operands only, one sign branch only). Say what is restricted in `evidence`. |
| `title_only` | A stage name or docstring claims it; the builder does not implement it. **Report loudly — this is the class that fooled the name-based scan.** |
| `gap` | Not present anywhere. |
| `unverified` | You believe it is covered but did not open the source. Acceptable to submit; it flags follow-up. |

## Granularity

Aim for the size of one trace step, not one textbook chapter.

- Too coarse: `calc.integration` — that is a whole band.
- Right: `calc.int.by_parts`, `calc.int.u_substitution`, `calc.int.partial_fractions`.
- Too fine: `calc.int.by_parts_with_polynomial_times_exponential` — that is an
  *instance shape* of `by_parts`, and belongs in `notes`, not its own atom.

Rule of thumb: if two candidates would share the same `route:` label in a trace,
they are one atom.

## Scope discipline

This is an inventory, not an implementation. Do **not** write or modify generators,
stage configs, tests, or curriculum files. The output of this task is exactly one
YAML file plus a short summary. Design happens after the full inventory is in.
