"""Integration helpers for selected RL experiments."""

from __future__ import annotations

from dataclasses import dataclass

from mmc.rl.compiler import RolloutGraphCompiler
from mmc.rl.dsl import build_rollout_graph
from mmc.rl.rollout import default_gates, default_parsers
from mmc.rl.schema import CompiledRolloutGraph
from mmc.rl.selection import RLExperimentSelection
from mmc.rl.source import CompiledRolloutSource, compile_source_tasks


@dataclass(frozen=True, slots=True)
class CompiledRLExperiment:
    selection: RLExperimentSelection
    graph: CompiledRolloutGraph


def compile_selected_experiment(selection: RLExperimentSelection) -> CompiledRLExperiment:
    graph = build_rollout_graph(
        selection.rollout.id,
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )
    graph = RolloutGraphCompiler(
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    ).compile(graph.spec)
    return CompiledRLExperiment(selection=selection, graph=graph)


def compile_experiment_tasks(
    selection: RLExperimentSelection,
    *,
    count: int,
    split: str = "sample",
) -> tuple[CompiledRolloutSource, ...]:
    return compile_source_tasks(
        selection.source,
        count=count,
        split=split,
        recipe_id=f"rl.{selection.name}.{selection.rollout.id}",
    )
