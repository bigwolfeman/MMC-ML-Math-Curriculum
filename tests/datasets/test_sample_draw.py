"""The tool-record emitter draws the question a training shard draws
(REVIEW-2 M-3). A shard sample with sample seed s = epoch_seed + idx is
generated with Random(s) under the stage's digit limits and spun
deterministically at s + SPIN_SEED_OFFSET; `tool_records.draw.Drawer.draw(stage,
s, j)` must produce the same formatted question for every generator j the stage
registers (STYLE §6.5: the shard builder chooses among all of them)."""
from __future__ import annotations

import random

import pytest

from olympiad_data.datasets import sample_draw as SD
from olympiad_data.datasets import shard_manager as SM

STAGES = ["2.3", "3.3", "8.3", "16.9"]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _shard_questions(stage: str, n: int, monkeypatch, index: int = 0) -> tuple:
    """(epoch_seed, [question of sample idx]) from the real shard path, with
    a formatter that records the spun question instead of tokenizing. The
    registry is narrowed to generator `index` of the stage, so every sample
    of the shard is that generator's."""
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.language import create_spinner

    name = GeneratorRegistry.for_stage(stage, instantiate=False)[index]
    gen = GeneratorRegistry.get(name)
    monkeypatch.setattr(GeneratorRegistry, "for_stage",
                        classmethod(lambda cls, st, instantiate=True, **kw: [gen] if instantiate else [name]))
    seen = {}
    real = ProblemFormatter()

    class Recorder:
        def format(self, spun):
            out = real.format(spun)
            seen[len(seen)] = out.text.split("\n<|S|>", 1)[0]
            return out

    mgr = SM.ShardManager(tokenizer=_Tok(), word_spinner=create_spinner(seed=7), formatter=Recorder(),
                          config=SM.ShardConfig(shard_size=n, max_seq_len=4096, generation_workers=1,
                                                certification_manifest=False, require_certification=False,
                                                enforce_length_gate=False),
                          seed=11)
    mgr._generate_shard(stage, 1.0, generation_epoch=0)
    epoch_seed = 11 + SM._stable_stage_seed(stage)
    return epoch_seed, [seen[i] for i in range(n)]


class _Tok:
    pad_token_id = 0
    eos_token_id = 1

    def _one(self, text):
        ids = [ord(c) % 97 + 2 for c in text]
        return {"input_ids": ids, "offset_mapping": [(i, i + 1) for i in range(len(ids))]}

    def __call__(self, text, return_tensors=None, return_offsets_mapping=True, add_special_tokens=True):
        if isinstance(text, (list, tuple)):
            enc = [self._one(t) for t in text]
            return {"input_ids": [e["input_ids"] for e in enc], "offset_mapping": [e["offset_mapping"] for e in enc]}
        return self._one(text)

    def encode(self, text, add_special_tokens=True):
        return self._one(text)["input_ids"]


@pytest.mark.parametrize("stage", STAGES)
def test_emitter_question_equals_shard_question(stage, drawer, monkeypatch):
    n = 12
    epoch_seed, questions = _shard_questions(stage, n, monkeypatch)
    got = [drawer.draw(stage, epoch_seed + idx).question for idx in range(n)]
    assert got == questions


@pytest.mark.parametrize("stage,index", [("2.14", 1), ("6.10.1", 1), ("6.10.1", 2)])
def test_every_generator_draw_equals_the_shard_draw(stage, index, drawer, monkeypatch):
    n = 12
    assert len(drawer.generator_names(stage)) > index  # read before the registry is narrowed below
    epoch_seed, questions = _shard_questions(stage, n, monkeypatch, index)
    got = [drawer.draw(stage, epoch_seed + idx, index).question for idx in range(n)]
    assert got == questions


def test_spin_seed_is_offset_from_the_sample_seed():
    class Spy:
        def spin_problem_deterministic(self, problem, *, seed):
            return seed

    assert SD.spin_sample(Spy(), object(), sample_seed=5) == 5 + SD.SPIN_SEED_OFFSET
