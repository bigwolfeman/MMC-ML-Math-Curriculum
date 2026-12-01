"""Load artifacts written before the package rename (olympiad_data -> mmc, 2026-11-30).

Checkpoints and other pickles store classes by their full module path. Every checkpoint written before
the rename names ``olympiad_data.<module>.<Class>``. ``install()`` registers an import alias so that old
path resolves to the same module under ``mmc``; ``LEGACY_PACKAGE`` also feeds the ``weights_only``
allow-list in ``training.checkpoint_io``. Nothing new is ever written under the old name.
"""
from __future__ import annotations

import importlib
import importlib.abc
import importlib.machinery
import sys

LEGACY_PACKAGE = "olympiad_data"
PACKAGE = "mmc"
# Config values renamed with the package; an old checkpoint's resolved config still carries them.
LEGACY_POLICY_NAMES = {"olympiad_certified": "curriculum_certified"}


def legacy_name(qualified: str) -> str:
    """The pre-rename spelling of a ``mmc.`` module path."""
    assert qualified == PACKAGE or qualified.startswith(PACKAGE + "."), qualified
    return LEGACY_PACKAGE + qualified[len(PACKAGE):]


class _LegacyAlias(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == LEGACY_PACKAGE or fullname.startswith(LEGACY_PACKAGE + "."):
            return importlib.machinery.ModuleSpec(fullname, self, is_package=True)
        return None

    def create_module(self, spec):
        module = importlib.import_module(PACKAGE + spec.name[len(LEGACY_PACKAGE):])
        sys.modules[spec.name] = module
        return module

    def exec_module(self, module):
        return None


def install() -> None:
    """Register the alias once; idempotent."""
    if not any(isinstance(f, _LegacyAlias) for f in sys.meta_path):
        sys.meta_path.insert(0, _LegacyAlias())  # ahead of PathFinder, which would load a second copy
