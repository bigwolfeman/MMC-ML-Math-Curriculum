The list stages will run is defined in a run config. Like stage2_full.yaml.

This provides granular control over what gets trained, for how long, and in what order.
It can also chain load other configs.

Stages are categorized like this:
2 - loads everything in its substages.
2.1 - a sub stage.
2.12.1 a sub sub stage, for more gentle learning and faster convergence.

## Architecture reference

Core data-generation, training, and Trace DSL docs:

[references/README.md](references/README.md)

Layout: **`NN-category/stage-{parent}/{substage}.md`** — eleven numbered curriculum categories in training order. See [Stage glossary](references/stages/README.md).