"""Exactly one module-level definition of the canonical minus glyph.

Background, measured 2026-09-14: 17 files across ``generators/``,
``symbolic/`` and ``core/`` each independently defined their own copy of
U+2212 MINUS SIGN (``MINUS``, ``_MINUS``, ``_UMINUS``, ``SCRATCH_MINUS``).
All 17 held the same value, so this was a *latent* hazard rather than a live
bug -- but it is exactly the hazard that already bit this project twice: a
grader that folded U+2212 to ASCII on only one side (see
``core/text_norm.py``'s module docstring), and the mixed-glyph trace line
``core/generators/trace_notation.py`` documents in its own header
(``p²−2q=-1²−2·3``). A second, silently-drifted definition is how that class
of bug comes back.

The fix consolidates to one literal definition, at
``olympiad_data.core.text_norm.RENDER_MINUS``, with every other module
re-exporting or importing that name unchanged. This test is the gate that
keeps it that way: it scans every module-level assignment in ``src/`` with
``ast`` (not a regex over source text, which a reformatted string could
dodge) and fails the moment an 18th definition appears.

A module *importing* and re-exporting the name (``MINUS = RENDER_MINUS``,
``SCRATCH_MINUS = RENDER_MINUS``) is not a new definition -- the right-hand
side is a name reference, not a string literal -- so those are intentionally
invisible to this scan.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

# The one place the glyph itself is allowed to appear as a literal.
_CANONICAL_MODULE = "src/olympiad_data/core/text_norm.py"
_CANONICAL_NAME = "RENDER_MINUS"

# U+2212 MINUS SIGN -- the exact glyph this repeatedly drifted on. Written as
# an escape, not the raw character, so this file itself cannot be mistaken by
# a future find-and-replace for one of the definitions it is guarding.
_GLYPH = "−"

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SRC_ROOT = _REPO_ROOT / "src"


def _module_level_glyph_assignments(src_root: Path) -> list[tuple[str, str]]:
    """Return (relative_path, target_name) for every module-level assignment
    of a bare string literal equal to the canonical minus glyph.

    Deliberately restricted to the module's top-level statement list
    (``tree.body``, not a generic ``ast.walk``): an assignment inside a
    function body (a local alias, a default computed at call time) is not a
    second *definition* of the constant, and flagging it would make the test
    fail on ordinary code that merely uses the imported name.
    """
    hits: list[tuple[str, str]] = []
    for path in sorted(src_root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        try:
            source = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        try:
            tree = ast.parse(source, filename=str(path))
        except SyntaxError:
            continue

        rel = str(path.relative_to(src_root.parent))
        for node in tree.body:
            if isinstance(node, ast.Assign):
                targets = node.targets
                value = node.value
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                targets = [node.target]
                value = node.value
            else:
                continue

            if not (isinstance(value, ast.Constant) and value.value == _GLYPH):
                continue

            for target in targets:
                if isinstance(target, ast.Name):
                    hits.append((rel, target.id))
    return hits


def test_exactly_one_minus_glyph_definition() -> None:
    hits = _module_level_glyph_assignments(_SRC_ROOT)

    assert hits, (
        "Found zero module-level definitions of the canonical minus glyph "
        f"(U+2212) under src/. Expected exactly one, at "
        f"{_CANONICAL_MODULE}::{_CANONICAL_NAME}. If that module moved, "
        "update this test's _CANONICAL_MODULE/_CANONICAL_NAME to match."
    )

    assert len(hits) == 1, (
        f"Found {len(hits)} module-level definitions of the U+2212 minus "
        f"glyph, expected exactly 1: {hits}. Only "
        f"{_CANONICAL_MODULE}::{_CANONICAL_NAME} may assign the literal "
        "glyph directly. Every other module must import it (or re-export it "
        "under a compatibility name, e.g. "
        "`from olympiad_data.core.text_norm import RENDER_MINUS as MINUS`) "
        "rather than writing a second copy of the character."
    )

    (path, name) = hits[0]
    assert (path, name) == (_CANONICAL_MODULE, _CANONICAL_NAME), (
        f"The one definition found is {path}::{name}, not the canonical "
        f"{_CANONICAL_MODULE}::{_CANONICAL_NAME}. Either move the literal "
        "back to the canonical module, or update this test's constants if "
        "the canonical home has deliberately moved."
    )


def test_scanner_actually_detects_a_literal_definition(tmp_path: Path) -> None:
    """Negative control for the scanner itself: prove it can see a hit at
    all, independent of the real tree's current state. Without this, a typo
    in the AST matching logic (e.g. matching the wrong Constant type) could
    make the main test above pass for the wrong reason -- "nothing found
    because the scanner is broken" looks identical to "nothing found because
    the tree is clean" unless something here forces a real positive.
    """
    decoy_root = tmp_path / "pkg"
    decoy_root.mkdir()
    (decoy_root / "drifted.py").write_text('SECOND_MINUS = "−"\n', encoding="utf-8")
    (decoy_root / "clean.py").write_text(
        'from pkg.drifted import SECOND_MINUS as MINUS  # re-export, not a definition\n'
        'ASCII_MINUS = "-"  # different character entirely\n',
        encoding="utf-8",
    )

    hits = _module_level_glyph_assignments(decoy_root)
    assert hits == [("pkg/drifted.py", "SECOND_MINUS")], hits


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
