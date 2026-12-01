from __future__ import annotations

import torch
import torch.nn as nn
import pytest

from olympiad_data.training.teacher_forcing import (
    TeacherForcingConfig,
    TeacherForcingTrainer,
)


class TinyGenerator(nn.Module):
    def __init__(self, vocab_size: int):
        super().__init__()
        self.embed = nn.Embedding(vocab_size, 2)
        self.head = nn.Linear(2, vocab_size, bias=False)


def test_teacher_forcing_load_checkpoint_expands_runtime_vocab_in_memory_only(tmp_path):
    old_vocab = 2
    new_vocab = 4
    old_generator = TinyGenerator(old_vocab)
    with torch.no_grad():
        old_generator.embed.weight.copy_(torch.tensor([[1.0, 3.0], [5.0, 7.0]]))
        old_generator.head.weight.copy_(torch.tensor([[11.0, 13.0], [17.0, 19.0]]))

    checkpoint_path = tmp_path / "old.pt"
    torch.save(
        {
            "generator_state_dict": old_generator.state_dict(),
            "global_step": 17,
        },
        checkpoint_path,
    )
    before_bytes = checkpoint_path.read_bytes()

    new_generator = TinyGenerator(new_vocab)
    trainer = TeacherForcingTrainer(
        config=TeacherForcingConfig(enabled=False),
        generator=new_generator,
        gen_optimizer=torch.optim.AdamW(new_generator.parameters()),
    )

    trainer.load_checkpoint(
        str(checkpoint_path),
        load_optimizer=False,
        runtime_compact_vocab_size=new_vocab,
        runtime_vocab_table_keys=("embed.weight", "head.weight"),
        runtime_vocab_init="mean",
    )

    assert checkpoint_path.read_bytes() == before_bytes
    assert trainer.global_step == 17
    assert torch.equal(new_generator.embed.weight[:old_vocab], old_generator.embed.weight)
    assert torch.equal(new_generator.head.weight[:old_vocab], old_generator.head.weight)
    assert torch.equal(
        new_generator.embed.weight[old_vocab:],
        torch.tensor([[3.0, 5.0], [3.0, 5.0]]),
    )
    assert torch.equal(
        new_generator.head.weight[old_vocab:],
        torch.tensor([[14.0, 16.0], [14.0, 16.0]]),
    )


def _checkpoint_with_adamw_state(tmp_path):
    generator = TinyGenerator(4)
    gen_optimizer = torch.optim.AdamW(generator.parameters())
    generator.embed.weight.sum().backward()
    gen_optimizer.step()
    trainer = TeacherForcingTrainer(
        config=TeacherForcingConfig(enabled=False),
        generator=generator,
        gen_optimizer=gen_optimizer,
    )
    trainer.global_step = 17
    path = tmp_path / "adamw.pt"
    trainer.save_checkpoint(
        str(path),
        extra_state={
            "resolved_training_config": {
                "trainer": {"optimizer": {"name": "adamw"}}
            }
        },
    )
    return path


def test_strict_resume_rejects_optimizer_family_change(tmp_path):
    path = _checkpoint_with_adamw_state(tmp_path)
    generator = TinyGenerator(4)
    trainer = TeacherForcingTrainer(
        config=TeacherForcingConfig(enabled=False),
        generator=generator,
        gen_optimizer=torch.optim.AdamW(generator.parameters()),
    )

    with pytest.raises(
        RuntimeError, match="generator optimizer changed across strict resume"
    ):
        trainer.load_checkpoint(
            str(path),
            runtime_optimizer_name="ademamix_b1zero",
            optimizer_resume_policy="strict",
        )


def test_fresh_resume_explicitly_discards_generator_optimizer_state(tmp_path):
    path = _checkpoint_with_adamw_state(tmp_path)
    generator = TinyGenerator(4)
    gen_optimizer = torch.optim.AdamW(generator.parameters())
    trainer = TeacherForcingTrainer(
        config=TeacherForcingConfig(enabled=False),
        generator=generator,
        gen_optimizer=gen_optimizer,
    )

    trainer.load_checkpoint(
        str(path),
        runtime_optimizer_name="ademamix_b1zero",
        optimizer_resume_policy="fresh",
    )

    assert trainer.global_step == 17
    assert gen_optimizer.state == {}
