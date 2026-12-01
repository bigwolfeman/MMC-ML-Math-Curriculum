"""Install the PRE-REPAIR c1/c3/c4 data builders, in-process, from git HEAD.

`test_verified_goal_breadth_c134_instance_space.py` is only evidence if it has
been seen to FAIL on the generators it was written against. This module is how
that is shown without touching the working tree: it reads the three cluster
modules out of `git show HEAD:...`, executes each in a private namespace, and
rebinds `verified_goal_breadth._DATA_BUILDERS` to the old builders.

`register_root` is idempotent (it returns early when the root is already
registered), so executing the old source does NOT re-register on its own -- the
rebinding below is deliberate and explicit.

Usage (`tests/` carries no `__init__.py`, so the plugin is addressed through
`tests` on the path rather than as `tests.generators.…`)::

    PYTHONPATH=tests ./.venv/bin/pytest \\
        tests/generators/test_verified_goal_breadth_c134_instance_space.py \\
        -p generators._pre_repair_breadth_c134 -q

With the plugin loaded the gate must fail, and fail on exactly the stages the
repair widened: `22 failed, 62 passed` on 2026-08-01. Never import this from the
test itself -- a gate that installs its own mutation proves nothing.
"""
from __future__ import annotations

import subprocess
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# cluster module basename -> the (root, builder attribute) pairs it owns
CLUSTERS = {
    "verified_goal_breadth_c1": ((72, "_functions72_data"), (73, "_complex73_data")),
    "verified_goal_breadth_c3": ((77, "_numerical77_data"), (78, "_information78_data"),
                                 (79, "_modeling79_data"), (80, "_measure80_data")),
    "verified_goal_breadth_c4": ((81, "_topology81_data"), (82, "_category82_data"),
                                 (83, "_synthesis83_data"), (84, "_broad84_data")),
}


def _head_source(basename: str) -> str:
    relative = f"src/olympiad_data/generators/{basename}.py"
    return subprocess.run(
        ["git", "show", f"HEAD:{relative}"],
        cwd=REPO, check=True, capture_output=True, text=True,
    ).stdout


def install() -> None:
    import olympiad_data.generators  # noqa: F401  registers the current builders
    from olympiad_data.generators import verified_goal_breadth

    for basename, roots in CLUSTERS.items():
        module = types.ModuleType(f"_pre_repair_{basename}")
        module.__dict__["__file__"] = f"<HEAD:{basename}.py>"
        exec(compile(_head_source(basename), module.__dict__["__file__"], "exec"),
             module.__dict__)
        for root, attribute in roots:
            verified_goal_breadth._DATA_BUILDERS[root] = getattr(module, attribute)


def pytest_configure(config):  # noqa: ARG001  pytest plugin hook
    install()


if __name__ == "__main__":
    install()
    print("pre-repair c1/c3/c4 builders installed")
