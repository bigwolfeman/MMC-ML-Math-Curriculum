import logging

import train_olympiad
from train_olympiad import (
    TrainingProgressBar,
    configure_training_console_logging,
    format_curriculum_route,
)


STAGES = [
    "3.1.1",
    "3.1.2",
    "3.1.3",
    "3.2",
    "3.3",
    "3.15.4",
    "4.1",
]


def test_training_console_suppresses_dataset_info_but_keeps_warnings():
    parent = logging.getLogger("olympiad_data.datasets")
    child = logging.getLogger("olympiad_data.datasets.shard_manager")
    old_parent_level = parent.level
    old_child_level = child.level
    try:
        parent.setLevel(logging.NOTSET)
        child.setLevel(logging.NOTSET)
        configure_training_console_logging()

        assert not child.isEnabledFor(logging.INFO)
        assert child.isEnabledFor(logging.WARNING)
        assert child.isEnabledFor(logging.ERROR)
    finally:
        parent.setLevel(old_parent_level)
        child.setLevel(old_child_level)


def test_curriculum_route_shows_current_upcoming_and_next_parent_boundary():
    line = format_curriculum_route("3.1.2", STAGES, width=160)

    assert "To Stage 4" in line
    assert "2/6" in line
    assert "[3.1.2] -> 3.1.3 -> 3.2 -> 3.3 -> 3.15.4 -> Stage 4" in line
    assert len(line) <= 160


def test_curriculum_route_compacts_without_losing_final_gate():
    stages = ["3.1.1", "3.1.2", *(f"3.{i}" for i in range(2, 16)), "4.1"]
    line = format_curriculum_route("3.1.2", stages, width=80)

    assert "[3.1.2]" in line
    assert "..." in line
    assert "3.15 -> Stage 4" in line
    assert len(line) <= 80

    narrow = format_curriculum_route("3.1.2", stages, width=40)
    assert "[3.1.2]" in narrow
    assert "3.15 => S4" in narrow
    assert len(narrow) <= 40


def test_progress_display_places_route_above_unchanged_training_bar(monkeypatch):
    instances = []

    class FakeTqdm:
        def __init__(self, *args, **kwargs):
            self.kwargs = kwargs
            self.n = kwargs.get("initial", 0)
            self.postfix = ""
            self.descriptions = []
            self.closed = False
            instances.append(self)

        def set_description_str(self, value, refresh=True):
            self.descriptions.append(value)

        def set_description(self, value):
            self.descriptions.append(value)

        def set_postfix(self, value, refresh=False):
            self.postfix = value

        def set_postfix_str(self, value, refresh=False):
            self.postfix = value

        def refresh(self):
            return None

        def close(self):
            self.closed = True

        def write(self, message):
            return None

    monkeypatch.setattr(train_olympiad, "tqdm", FakeTqdm)
    monkeypatch.setattr(train_olympiad.sys.stdout, "isatty", lambda: True)
    progress = TrainingProgressBar(
        total_steps=1000,
        stage_sequence=STAGES,
    )

    assert len(instances) == 2
    route_row, training_row = instances
    assert route_row.kwargs["position"] == 0
    assert route_row.kwargs["bar_format"] == "{desc}"
    assert training_row.kwargs["position"] == 1
    assert training_row.kwargs["bar_format"] == (
        "{desc} | {bar} | {n_fmt}/{total_fmt} "
        "[{elapsed}<{remaining}, {rate_fmt}]"
    )

    progress.update(
        step=350010,
        metrics={"loss_gen": 0.1, "loss_nll": 0.1, "samples_per_sec": 48},
        current_lr=3e-4,
        stage="3.1.2",
    )

    assert route_row.descriptions
    assert "[3.1.2]" in route_row.descriptions[-1]
    assert training_row.descriptions[-1] == "Stage 3.1.2"
    assert training_row.n == 350010

    progress.close()
    assert route_row.closed and training_row.closed
