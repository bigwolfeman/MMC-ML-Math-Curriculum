from __future__ import annotations

from types import SimpleNamespace

from olympiad_data.training import wandb_logger


class FakeWandb:
    AlertLevel = SimpleNamespace(INFO="info", WARN="warn")

    def __init__(self) -> None:
        self.init_calls = []
        self.log_calls = []
        self.finish_calls = 0

    def init(self, **kwargs):
        self.init_calls.append(dict(kwargs))
        return SimpleNamespace(log=lambda payload, step=None: self.log_calls.append((dict(payload), step)))

    def log(self, payload, step=None):
        self.log_calls.append((dict(payload), step))

    def finish(self):
        self.finish_calls += 1


def test_wandb_logger_offline_mode_creates_real_offline_run(monkeypatch):
    fake = FakeWandb()
    monkeypatch.setattr(wandb_logger, "WANDB_AVAILABLE", True)
    monkeypatch.setattr(wandb_logger, "wandb", fake)
    monkeypatch.delenv("WANDB_MODE", raising=False)

    logger = wandb_logger.WandBLogger(
        project="olympiad-ai-rl",
        run_name="offline-test",
        config={"lr": 1.0e-6},
        tags=["rl"],
        offline=True,
    )
    logger.log({"loss": 0.25}, step=3)
    logger.finish()

    assert logger.enabled is True
    assert logger.offline is True
    assert fake.init_calls == [
        {
            "project": "olympiad-ai-rl",
            "name": "offline-test",
            "config": {"lr": 1.0e-6},
            "tags": ["rl"],
            "mode": "offline",
            "reinit": "finish_previous",
        }
    ]
    assert fake.log_calls == [({"loss": 0.25}, 3)]
    assert fake.finish_calls == 1
