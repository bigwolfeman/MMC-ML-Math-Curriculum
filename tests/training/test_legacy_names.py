"""Checkpoints written before the olympiad_data -> mmc rename still load (mmc.legacy_names)."""
from __future__ import annotations

import importlib
import pickle
from contextlib import contextmanager

import torch

import mmc
from mmc.legacy_names import LEGACY_PACKAGE, legacy_name
from mmc.training.checkpoint_io import load_training_checkpoint
from mmc.training.teacher_forcing import TeacherForcingConfig


@contextmanager
def _pickled_under_legacy_name(cls):
    """Make pickle write ``cls`` under its pre-rename module path, as an old checkpoint does."""
    current = cls.__module__
    cls.__module__ = legacy_name(current)
    try:
        yield
    finally:
        cls.__module__ = current


def test_the_legacy_package_is_the_same_module_objects():
    assert importlib.import_module(LEGACY_PACKAGE) is mmc
    legacy = importlib.import_module(legacy_name(TeacherForcingConfig.__module__))
    assert legacy is importlib.import_module(TeacherForcingConfig.__module__)


def test_a_legacy_pickle_loads_as_the_current_class():
    with _pickled_under_legacy_name(TeacherForcingConfig):
        blob = pickle.dumps(TeacherForcingConfig())
    assert LEGACY_PACKAGE.encode() in blob
    assert type(pickle.loads(blob)) is TeacherForcingConfig


def test_a_legacy_checkpoint_loads_under_weights_only(tmp_path):
    path = tmp_path / "legacy.pt"
    with _pickled_under_legacy_name(TeacherForcingConfig):
        torch.save({"config": TeacherForcingConfig(), "w": torch.arange(4)}, path)
    loaded = load_training_checkpoint(path)
    assert type(loaded["config"]) is TeacherForcingConfig
    assert torch.equal(loaded["w"], torch.arange(4))


def test_a_legacy_policy_name_resolves():
    from mmc.certification.policy import CURRICULUM_CERTIFIED_POLICY, get_certification_policy
    from mmc.legacy_names import LEGACY_POLICY_NAMES

    for old, new in LEGACY_POLICY_NAMES.items():
        assert new == CURRICULUM_CERTIFIED_POLICY.name
        assert get_certification_policy(old) is CURRICULUM_CERTIFIED_POLICY
