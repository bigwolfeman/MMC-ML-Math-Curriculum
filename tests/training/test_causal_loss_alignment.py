import torch
import torch.nn.functional as F
from types import SimpleNamespace

from olympiad_data.training.teacher_forcing import (
    TeacherForcingTrainer,
    align_causal_labels,
)


def test_full_logit_label_alignment_matches_shifted_cross_entropy_and_gradients():
    torch.manual_seed(7)
    logits = torch.randn(3, 5, 11, requires_grad=True)
    labels = torch.tensor(
        [[1, 2, 3, 4, 5], [6, 7, -100, 8, 9], [2, 1, 0, 3, -100]]
    )

    reference = F.cross_entropy(
        logits[:, :-1].contiguous().view(-1, logits.shape[-1]),
        labels[:, 1:].contiguous().view(-1),
        ignore_index=-100,
    )
    reference_grad = torch.autograd.grad(reference, logits, retain_graph=True)[0]

    aligned = align_causal_labels(labels)
    actual = F.cross_entropy(
        logits.view(-1, logits.shape[-1]), aligned.view(-1), ignore_index=-100
    )
    actual_grad = torch.autograd.grad(actual, logits)[0]

    torch.testing.assert_close(actual, reference)
    torch.testing.assert_close(actual_grad, reference_grad)
    assert torch.all(aligned[:, -1] == -100)


def test_weighted_nll_accepts_noncontiguous_dynamically_sliced_logits():
    torch.manual_seed(11)
    backing = torch.randn(2, 9, 13, requires_grad=True)
    logits = backing[:, :6, :]
    assert not logits.is_contiguous()
    labels = torch.randint(0, 13, (2, 6))

    trainer = object.__new__(TeacherForcingTrainer)
    trainer.config = SimpleNamespace(sharp_logits=False)
    trainer.token_weighter = None

    actual, stats = trainer._compute_weighted_nll_loss(logits, labels)
    expected = F.cross_entropy(logits.reshape(-1, 13), labels.reshape(-1))
    torch.testing.assert_close(actual, expected)
    assert stats == {}
    actual.backward()
    assert backing.grad is not None
