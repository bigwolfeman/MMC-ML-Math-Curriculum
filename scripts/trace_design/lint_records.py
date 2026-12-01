"""Lint every tool record in the trace-family files against STYLE.md (v2).

Each rule this script checks has an id (L01, L02, ...) that STYLE.md §10 lists
with its reason. A violation prints `FAIL <file>:<line> <rule> <message>`, and
the process exits 1 if there is any violation. Nothing is skipped silently: a
check that cannot run (Lean host down, a Lean run with no Lean output, a
sampler import error) is a failure (L51), and its result is never cached.

What it does, per record block (```record):

* re-draws the record's (stage, lane, seed) through the real training path
  (the draw at that seed of the stage's generator that draws the lane; every
  generator of a stage is drawn, STYLE §6.5) and checks the question, the
  lane and the guess against it (L10-L19);
* rebuilds the record bytes from the parts and checks the layout (L01-L09);
* finds the record's ```lane block (L67) and matches the body (Python) or the
  signature (Lean) against the lane's template (L32); checks that every
  question number reaches the body and that every other literal is a lane
  constant (L30, L31);
* Python: checks the canonical layout, the import rule, the one-print rule and
  the banned constructs statically (L20-L29), then RUNS the program twice in a
  fresh `./.venv/bin/python -I` with no prelude and compares its stdout to the
  guess with the typed comparator (L34-L37), and once more under a second hash
  seed: the stdout must not change, and every printed set display (and dict
  display's keys) must be in sorted order (L98, also on every filled draw);
* Lean: checks the header/open/signature layout, the one-form-per-concept rules
  and banned tactics statically (L40-L49, L58, L59, L68), then runs
  `lean_check.sh` on the body as written (L50-L52), and for a value record the
  body plus the lane's uniqueness theorem `u` and the refutations of its
  controls (L57, L64); a verdict record is checked against its lane's verdict
  table (L56);
* counts SmolLM2 tokens with the sampler's tokenizer and checks `tokens:` (L17);
  a record over 512 tokens is a warning, and its lane note must say why no
  shorter faithful form exists (L91).

Per ```control block (optional regression tests of a value record): the body
is the parent with every hole position set to `wrong:` and nothing else (L61),
Lean rejects it with real output and not on the signature line (L63), and the
refutation `¬ S[wrong]` built from `u` kernel-checks (L64).

Per ```coverage block: the (substage, lane) rows equal the live lane set of the
declared module or stage list, every row's status is backed by records, no
lane is covered twice, and every `§8` citation exists (L70-L78). Lane
predicates (`degenerate:`, `exclude:`) and verdict tables are checked against
the lane's draws over the coverage seeds (L56, L66).

File-level: no fenced `python` or `lean` block outside a record or control
(L80), no record-like text outside a record block (L81).

Beside records (`source: beside`) are design exemplars of a sibling stage. They
are linted for form but are NOT admissible data, and the report counts them
apart (STYLE.md §6.3, REVIEW-1 M-3).

Usage:
    ./.venv/bin/python scripts/trace_design/lint_records.py                 # all family files
    ./.venv/bin/python scripts/trace_design/lint_records.py FILE.md ...     # some files
    ./.venv/bin/python scripts/trace_design/lint_records.py --self-test     # fixtures
Options: --rules v1 (the STYLE.md v1 rule set and interim phrase bank, for
comparison), --no-lean (static Lean checks only; the run is INCOMPLETE),
--no-cache, --coverage-seeds N (default 400), --jobs N (concurrent Lean checks,
default 2: the 3070's four lean_check.sh slots are shared by every agent),
--census PATH (write per-file, per-rule violation counts as markdown).
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import difflib
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TRACES = REPO / "docs/specs/02-track-b-curriculum-and-rl/traces"
STYLE = TRACES / "STYLE.md"
VENV_PY = REPO / ".venv/bin/python"
LEAN_CHECK = HERE / "lean_check.sh"
SELF_TEST = HERE / "fixtures/broken_records.md"
L98_HASHSEED = 1  # L98: the second PYTHONHASHSEED every Python body runs under (the first is pyexec's 0)
SELF_TEST_V1 = HERE / "fixtures/broken_records_v1.md"
# REVIEW-2 M-11: a per-user cache (mode 0700) whose entries carry an HMAC under
# a key that lives outside the cache directory (mode 0600). A forged or edited
# entry fails the MAC and is re-run, never read.
DEFAULT_CACHE = Path(os.environ.get("TRACE_LINT_CACHE", Path.home() / ".cache/olympiad-trace-lint"))
CACHE_KEY = Path(os.environ.get("TRACE_LINT_CACHE_KEY", Path.home() / ".config/olympiad-trace-lint/cache.key"))

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))

import lanes as LN  # noqa: E402
from olympiad_data.tool_records import api_surface as API  # noqa: E402
from olympiad_data.tool_records.ops import compile as OC  # noqa: E402  Spec 03 op lanes (L99, L100)
from olympiad_data.tool_records import emit as EM  # noqa: E402  Spec 03 T-405 L-3: Lean op-lane theorems
import notation as NT  # noqa: E402
from canon_printer import canonical_python  # noqa: E402
from hash_scan import display_problems  # noqa: E402  L98: the one reader of printed display order

# The rule set in force. `--rules v1` restores STYLE.md v1 (interim phrase bank,
# polarity kind, hand-checked controls) so the pre-v2 files can be compared.
CFG = SimpleNamespace(v2=True)

EOS = "<|endoftext|>"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
PY_TYPES = {"int", "rational", "decimal", "decimals", "expr", "lexpr", "label", "set", "list", "tuple", "vector", "matrix", "record"}
LEAN_KINDS_V1 = {"value", "claim", "polarity"}
LEAN_KINDS_V2 = {"value", "claim", "verdict"}
KERNEL_BUDGET_MS = 10_000  # STYLE.md §5.5: kernel time per record body
# The Lean lanes that may raise L52 for their own records by a `kernel-budget:` line (lane_spec.KERNEL_BUDGET), each
# with the ruling. A raise on any other lane fails L52 at its lane block, and its records keep KERNEL_BUDGET_MS.
KERNEL_BUDGET_LANES = {
    ("15.9", "rook_forbidden_diagonal"): "maintainer 2026-10-05 (W-15): the statement counts the permutations by `decide` "
                                         "over Equiv.Perm (Fin 7), checked once per distinct statement (VerdictCache)",
}
TOKEN_SOFT_CAP = 512  # STYLE.md §9: reported, never a rejection

# STYLE.md v1 §2.1 interim bank: kept only for `--rules v1` and for stripping
# the old phrase when a family file is re-rendered (recanon.py).
INTERIM_PHRASES = {
    "python": ["Solve it programmatically.", "Solve this in Python.", "Write a Python program that computes the answer.",
               "Use Python to find the answer.", "Compute the answer with a Python program.", "Answer it by writing Python code."],
    "lean": ["Prove the result in Lean.", "State and prove the answer as a Lean theorem.", "Give a Lean proof of the answer.",
             "Formalize the answer in Lean and prove it.", "Write the answer as a Lean theorem with its proof.",
             "Answer with a Lean theorem and its proof."],
}

# L22: the import table. module -> (import line, how the program names it)
IMPORT_TABLE = {
    "decimal": "from decimal import Decimal",  # R-9 (S3-DEC): a decimal answer prints as a Decimal
    "fractions": "from fractions import Fraction",
    "itertools": "import itertools",
    "math": "import math",
    "sympy": "import sympy",
}
# L43: scoped notation -> the namespace a body must open to use it
LEAN_NOTATION_OPEN = {"π": "Real", "∠": "EuclideanGeometry", "∼": "Similar"}
# L47: names that resolve only under an `open` the rule never writes
LEAN_BARE_BANNED = [
    "sqrt", "exp", "log", "cos", "sin", "tan", "arctan", "arcsin", "arccos", "pi",
    "choose", "factorial", "totient", "gcd", "lcm", "floor", "ceil", "natAbs",
    "divisors", "primeFactors", "fib", "sigma", "rpow", "cosh", "sinh",
]
LEAN_BANNED_TOKENS = [
    (r"\bsorry\b", "sorry"), (r"\badmit\b", "admit"), (r"\bnative_decide\b", "native_decide"),
    (r"\bset_option\b", "set_option"), (r"\bpush_neg\b", "push_neg (deprecated at the pin)"),
    (r"\bexact\?", "exact?"), (r"\bapply\?", "apply?"), (r"\brw\?", "rw?"), (r"\bsimp\?", "simp?"),
    (r"--", "line comment"), (r"/-", "block comment"), (r"\bdecide\b(?! \+kernel)", "bare decide (use decide +kernel)"),
    (r"\bopen\b.*\bin\b", "open ... in"), (r"\baxiom\b", "axiom"), (r"\bunsafe\b", "unsafe"),
    (r"\bopaque\b", "opaque"), (r"\bimplemented_by\b", "implemented_by"), (r"\bextern\b", "extern"),
    (r"#(?!print)\w", "# command"), (r"\bOfReduceBool\b|\bofReduceBool\b", "ofReduceBool"),
]
LEAN_DECL = re.compile(r"^(theorem|lemma|def|abbrev|example|instance|structure|inductive|class|noncomputable|private|protected|namespace|section|end|variable|universe|open|import|attribute|macro|syntax|notation|local|scoped)\b")
LEAN_SYNTAXISH = re.compile(r"unexpected token|unknown identifier|unknown constant|unknown namespace|expected token|unexpected end of input|invalid field|unknown tactic|elaboration function .* has not been implemented")


# ---------------------------------------------------------------- data model

@dataclass
class Block:
    path: Path
    line: int  # 1-based line of the opening fence
    info: str
    text: str


@dataclass
class Record:
    path: Path
    line: int
    header: dict
    raw: str
    question: str = ""
    tool: str = ""
    body: str = ""
    guess: str = ""
    key: str = ""
    qtext: str = ""  # the DSL question without the phrase (sampler: the draw; beside: stripped)
    lane: object = None  # its LN.Lane, when one exists
    match: object = None  # LN.Match of the body/signature against the lane template
    surface: int = 0  # the index of the matched template among its outcome's templates (§8.4.1 surfaces)
    errors: list = field(default_factory=list)
    lean_result: dict | None = None
    # v2.2 (P-C): the answer typing and the holes come from the lane block, not the header
    outcome: str = ""  # "(value)", "(claim)" or the verdict label
    typ: str | None = None
    read: str | None = None
    holes: list = field(default_factory=list)


@dataclass
class Control:
    path: Path
    line: int
    header: dict
    body: str


class Report:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []  # (where, rule, message)
        self.warnings: list[str] = []
        self.incomplete: list[str] = []

    @property
    def failures(self) -> list[str]:
        return [f"FAIL {w} {r} {m}" for w, r, m in self.items]

    def fail(self, where: str, rule: str, msg: str) -> None:
        self.items.append((where, rule, msg))

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"WARN {where} {msg}")


def where(path: Path, line: int) -> str:
    try:
        rel = path.relative_to(REPO)
    except ValueError:
        rel = path
    return f"{rel}:{line}"


# ---------------------------------------------------------------- parsing

FENCE = re.compile(r"^(`{3,})(.*)$")


def fenced_blocks(path: Path) -> list[Block]:
    lines = path.read_text().split("\n")
    blocks, i = [], 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        ticks, info = m.group(1), m.group(2).strip()
        start = i
        i += 1
        body = []
        while i < len(lines) and lines[i] != ticks:
            body.append(lines[i])
            i += 1
        if i >= len(lines):
            raise SystemExit(f"{where(path, start + 1)}: unclosed fence")
        blocks.append(Block(path, start + 1, info, "\n".join(body)))
        i += 1
    return blocks


def split_header(block: Block) -> tuple[dict, str]:
    lines = block.text.split("\n")
    header = {}
    for idx, line in enumerate(lines):
        if line == "---":
            return header, "\n".join(lines[idx + 1:])
        if ":" not in line:
            raise ValueError(f"header line without ':' -> {line!r}")
        k, v = line.split(":", 1)
        k = k.strip()
        if k in header:
            raise ValueError(f"duplicate header key {k!r}")
        header[k] = v.strip()
    raise ValueError("no '---' line ends the header")


RECORD_RE = re.compile(
    r"\A(?P<q>.+?)\n<\|tool\|>(?P<tool>[a-z]+)\n(?P<body>.*)\n<\|/tool\|>\n<\|A\|>(?P<guess>.*)<\|/A\|>" + re.escape(EOS) + r"\Z",
    re.S,
)


def parse_phrases() -> dict[str, list[str]]:
    """The phrase bank in force: none under v2 (Spec 03 R-10, maintainer
    2026-09-30: the question is the bare question), or the interim bank of
    STYLE.md v1 (`--rules v1`)."""
    return {} if CFG.v2 else INTERIM_PHRASES


def phrase_of(seed: int, tool: str, bank: dict) -> tuple[str, bool]:
    """(phrase, is_suffix) for a seed under `--rules v1`: `bank[seed % 6]`,
    suffix when `(seed // 6) % 2 == 0`. v2 has no phrase (R-10)."""
    phrases = bank[tool]
    return phrases[seed % len(phrases)], (seed // len(phrases)) % 2 == 0


def expected_question(question: str, seed: int, tool: str, bank: dict, *, dual: bool) -> str:
    """L12: v2 (R-10): the record's question is the draw's question, byte for
    byte; T-012 (STYLE §2.1): a dual lane's question (`dual`: the lane has
    a Lean and a Python block) ends with its tool's identifier line
    (`record_format.tool_question`, the function admission calls). v1: the
    phrase and its position are a pure function of the seed (`dual` unused)."""
    if CFG.v2:
        return tool_question(question, tool, dual)
    phrase, suffix = phrase_of(seed, tool, bank)
    return f"{question} {phrase}" if suffix else f"{phrase} {question}"


def strip_phrase(question: str, seed: int, tool: str, bank: dict, *, dual: bool) -> str | None:
    """The question without the seed's phrase, or None when it does not carry
    it. v2 (R-10) has no phrase: the question itself, less the tool identifier
    line of a dual lane (T-012); None when a dual lane's question lacks it."""
    if CFG.v2:
        if not dual:
            return question
        tail = identifier_tail(tool)
        return question[: -len(tail)] if question.endswith(tail) else None
    phrase, suffix = phrase_of(seed, tool, bank)
    if suffix and question.endswith(" " + phrase):
        return question[: -len(phrase) - 1]
    if not suffix and question.startswith(phrase + " "):
        return question[len(phrase) + 1:]
    return None


def stage_key(stage: str) -> tuple:
    return tuple(int(p) for p in stage.split("."))


def band_tool_rule(stage: str) -> set[str]:
    """STYLE §6.1: the tools a band allows; v2.4 (K2): bands 15, 16, 20, 23, 31, 35 allow Python beside Lean, and so do
    the dual stages of `lane_spec.DUAL_STAGES` (maintainer ruling 6, 2026-11-06: 17.3, 25.16, 26.15 in bands 9-30)."""
    band = int(stage.split(".")[0])
    if band <= 8:
        return {"python"}
    if LN.dual_allowed(stage):
        return {"lean", "python"}
    if band <= 30:
        return {"lean"}
    return {"python", "lean"}


def is_dual(lanes: dict, stage: str, lane: str) -> bool:
    """v2.4 (K2): the lane has a Lean and a Python block; its draw key picks the tool."""
    return (stage, lane, "lean") in lanes and (stage, lane, "python") in lanes


@functools.lru_cache(maxsize=1)
def _repo_dual_lanes() -> frozenset:
    from olympiad_data.tool_records import family as FAM

    fam = FAM.load_family()
    return frozenset(k for k in fam.blocks if fam.is_dual(*k))


def repo_lane_is_dual(stage: str, lane: str) -> bool:
    """`is_dual` over every family file of the repo (`family.load_family`), for
    the scripts that rebuild a record's question outside a lint run
    (`requestion.py`, `recanon.py`, `lane_bootstrap.py`; T-012)."""
    return (stage, lane) in _repo_dual_lanes()


# ---------------------------------------------------------------- the typed comparator (STYLE §3, §7)
#
# One source: `olympiad_data.tool_records.comparator` (the admission path reads
# values with the same code). v2.1 kept a copy here and a parity test; v2.2
# imports it (S22, 2026-09-26).
from olympiad_data.core.record_format import TOOL_IDENTIFIER, identifier_tail, tool_question  # noqa: E402
from olympiad_data.core.text_norm import fold_dashes  # noqa: E402
from olympiad_data.datasets.sample_draw import DrawKeyCollision, check_draw_keys, stage_generator_names  # noqa: E402,F401
from olympiad_data.tool_records.comparator import (  # noqa: E402,F401
    RENDER_MINUS, THOUSANDS, ValueError_, _hashable, _is_int, _multimatch, _sympy, ambiguous_hyphens, canon,
    dsl_to_python, lean_hole_value, read_guess, read_stdout, same, same_form, seval, seval_rational_str, to_render_minus)


# ---------------------------------------------------------------- sampler

class Sampler:
    def __init__(self) -> None:
        from sample_stage import build_tokenizer, count, hold_machine_lock

        self._lock = hold_machine_lock()
        import olympiad_data.generators  # noqa: F401
        from olympiad_data.generators.registry import GeneratorRegistry
        from sample_stage import training_draw, training_problem, training_spin

        self.registry = GeneratorRegistry
        self.training_draw = training_draw
        self.training_problem = training_problem
        self.training_spin = training_spin
        self.tokenizer, self.formatter = build_tokenizer()
        self._count = count
        self._cache: dict = {}

    def count(self, text: str) -> int:
        return self._count(self.tokenizer, text)

    def release(self) -> None:
        """Drop the machine lock once all draws are done (tokenizing needs no lock)."""
        if self._lock is not None:
            self._lock.close()
            self._lock = None

    def _format(self, problem, spun) -> dict:
        text = self.formatter.format(spun).text
        return {
            "question": text.split("\n<|S|>", 1)[0],
            "answer": text.rsplit("<|A|>", 1)[1].split("<|/A|>", 1)[0].strip("\n"),
            "lane": problem.problem_type,
            "template": LN.template_key(getattr(problem, "question_template", "") or ""),
        }

    def generator_names(self, stage: str) -> list[str]:
        """Every generator the stage trains on, in registry order: the index
        is the generator index of STYLE §6.5 (0 is the one the v2.2 sampler
        drew alone)."""
        key = ("names", stage)
        if key not in self._cache:
            self._cache[key] = stage_generator_names(stage)
        return self._cache[key]

    def _draw_one(self, stage: str, seed: int, index: int) -> dict:
        """Generator `index` of the stage at sample seed `seed` (fresh
        instance, training path)."""
        key = ("one", stage, seed, index)
        if key not in self._cache:
            gen = self.registry.get(self.generator_names(stage)[index])
            problem, spun = self.training_draw(gen, stage, seed)
            d = self._format(problem, spun)
            d["seed"], d["generator"], d["gen"] = seed, self.generator_names(stage)[index], index
            self._cache[key] = d
        return self._cache[key]

    def draw(self, stage: str, seed: int, lane: str | None = None) -> dict:
        """The draw keyed (stage, lane, seed) (STYLE §6.5): the draw at `seed`
        of the one generator of the stage that draws `lane` there. With no
        `lane`, generator 0's draw. When no generator draws `lane` at `seed`,
        generator 0's draw with `lanes_at` (the lane of every generator
        there), so the caller's lane check names what the seed draws. A
        generator that raises is passed over unless no other generator draws
        the lane (its draw may be the key's)."""
        if lane is None:
            return self._draw_one(stage, seed, 0)
        found, lanes_at, errors = [], [], []
        for j in range(len(self.generator_names(stage))):
            try:
                d = self._draw_one(stage, seed, j)
            except Exception as exc:  # noqa: BLE001  raised below when it can hide the key
                errors.append(exc)
                continue
            lanes_at.append(d["lane"])
            if d["lane"] == lane:
                found.append(d)
        check_draw_keys(stage, seed, [d["lane"] for d in found])
        if found:
            return found[0]
        if errors:
            raise errors[0]
        return {**self._draw_one(stage, seed, 0), "lanes_at": lanes_at}

    def draws_at(self, stage: str, seed: int) -> list[dict]:
        """The draw of every generator of the stage at `seed`, in generator
        order; DrawKeyCollision when two draw one lane."""
        out = [self._draw_one(stage, seed, j) for j in range(len(self.generator_names(stage)))]
        check_draw_keys(stage, seed, [d["lane"] for d in out])
        return out

    def draws(self, stage: str, n: int) -> list[dict]:
        """Seeds 1..n of EVERY generator of a substage through the training
        path (STYLE §6.5), generator 0's seeds first: lane, question, DSL
        answer, seed, generator. A draw whose spin or format raises keeps its
        lane and has question None (the coverage lane set is the
        generators', as in v1). Raises DrawKeyCollision when two generators
        draw one lane at one seed: (stage, lane, seed) keys every rule that
        reads these draws."""
        key = ("draws", stage, n)
        if key in self._cache:
            if isinstance(self._cache[key], Exception):
                raise self._cache[key]
            return self._cache[key]
        if self._lock is None:
            raise RuntimeError("draws() after release(): prefetch first")
        names = self.generator_names(stage)
        out = []
        for index, name in enumerate(names):
            gen = self.registry.get(name)
            for seed in range(1, n + 1):
                problem = self.training_problem(gen, stage, seed)
                try:
                    d = self._format(problem, self.training_spin(problem, seed))
                except Exception as exc:  # recorded, reported by the rules that need the text
                    d = {"question": None, "answer": None, "lane": problem.problem_type, "error": repr(exc)[:200],
                         "template": LN.template_key(getattr(problem, "question_template", "") or "")}
                d["seed"], d["generator"], d["gen"] = seed, name, index
                out.append(d)
        if len(names) > 1:
            by_seed: dict = {}
            for d in out:
                by_seed.setdefault(d["seed"], []).append(d["lane"])
            for seed, lanes in by_seed.items():
                check_draw_keys(stage, seed, lanes)
        self._cache[key] = out
        return out

    def lanes(self, stage: str, n: int) -> set[str]:
        return {d["lane"] for d in self.draws(stage, n)}

    def stage_unit(self, stage: str) -> tuple | None:
        """(generator source module, band) of a registered substage: the unit
        L77 partitions (REVIEW-2 M-8), or None for an unregistered stage. The
        module is generator 0's even when the stage registers several
        generators (STYLE §6.5): a unit partitions stages, and a stage has one
        coverage block, which covers the lanes of all its generators."""
        names = self.registry.for_stage(stage, instantiate=False)
        if not names:
            return None
        return (self.registry.source_file(names[0]) or "?", int(stage.split(".")[0]))

    def unit_stages(self, unit: tuple) -> list[str]:
        """Every registered substage of a (module, band) unit."""
        key = ("units",)
        if key not in self._cache:
            table: dict = {}
            for st in self.registry.list_stages():
                if isinstance(st, str) and "." in st:
                    u = self.stage_unit(st)
                    if u:
                        table.setdefault(u, []).append(st)
            self._cache[key] = {u: sorted(v, key=stage_key) for u, v in table.items()}
        return self._cache[key].get(unit, [])

    def module_stages(self, substr: str) -> list[str]:
        key = ("module", substr)
        if key not in self._cache:
            from dump_lanes import stages_for_module

            self._cache[key] = stages_for_module(substr)
        return self._cache[key]


# ---------------------------------------------------------------- python checks

def py_expected_imports(tree: ast.Module) -> list[str]:
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id in IMPORT_TABLE and node.value.id not in {"decimal", "fractions"}:
                used.add(node.value.id)
        if isinstance(node, ast.Name) and node.id in {"Fraction", "Decimal"}:
            used.add("fractions" if node.id == "Fraction" else "decimal")
    return [IMPORT_TABLE[m] for m in sorted(used)]


PY_BANNED_CALLS = {"str", "repr", "format", "round", "float", "divmod", "input", "open", "eval", "exec",
                   "__import__", "compile", "globals", "locals", "vars", "getattr", "setattr", "print_function"}
PY_ALLOWED_STMTS = (ast.Import, ast.ImportFrom, ast.Assign, ast.Expr)


PY_FLOAT_PATH = {"math": {"sqrt", "log", "log2", "log10", "exp", "sin", "cos", "tan", "atan", "asin", "acos", "pi", "e", "pow", "fsum", "hypot", "dist"},
                 "sympy": {"Float", "nsimplify", "N", "evalf", "RealNumber"}}


def printer_drift() -> str | None:
    """REVIEW-1 m-10: the canonical printer is vendored (canon_printer.py).
    Report, as a note, when the running interpreter's `ast.unparse` differs
    from it on a probe program; the vendored printer stays the standard."""
    probe = "x = sympy.Matrix([[1, -2], [3, 4]])\nprint(any(k % 2 == 0 for k in range(10)), (a, b), -x ** 2, 'q')"
    mine = canonical_python(probe)
    theirs = ast.unparse(ast.parse(probe)).replace("any((k % 2 == 0 for k in range(10)))", "any(k % 2 == 0 for k in range(10))")
    return None if mine == theirs else f"this interpreter's ast.unparse differs from the vendored printer on the probe: {theirs!r}"


def lint_python_static(rec: Record, rep: Report, lane=None) -> None:
    """The static rules of a Python record body. `lane` is the record's lane block: an op lane's program may hold
    the one search loop an op emitter declares (STYLE §4.3, maintainer 2026-10-05; its form is `ops.compile.loop_problems`,
    and L83 requires the body to be a program the op compiles), a template lane's program may not."""
    w = where(rec.path, rec.line)
    body = rec.body
    try:
        tree = ast.parse(body)
    except SyntaxError as exc:
        rep.fail(w, "L20", f"program does not parse: {exc}")
        return
    canonical = canonical_python(body)
    if canonical != body:
        diff = "\n".join(difflib.unified_diff(body.split("\n"), canonical.split("\n"), "record", "canonical", lineterm="", n=0))
        rep.fail(w, "L21", f"program is not in canonical form (STYLE §4.1):\n{diff}")
    stmts = tree.body
    n_imp = 0
    while n_imp < len(stmts) and isinstance(stmts[n_imp], (ast.Import, ast.ImportFrom)):
        n_imp += 1
    got = [ast.unparse(s) for s in stmts[:n_imp]]
    want = py_expected_imports(tree)
    if got != want:
        rep.fail(w, "L22", f"import lines {got} != required {want} (the import table, sorted by module)")
    op_lane = lane is not None and lane.is_op_lane
    bound_before: list = []
    loops = 0
    for s in stmts[n_imp:]:
        if isinstance(s, (ast.Import, ast.ImportFrom)):
            rep.fail(w, "L22", f"import after the first statement: {ast.unparse(s)!r}")
        if op_lane and isinstance(s, (ast.While, ast.For)):
            loops += 1
            for problem in OC.loop_problems(s, bound_before) + (["more than one search loop"] if loops > 1 else []):
                rep.fail(w, "L23", f"search loop: {problem}")
            continue
        if isinstance(s, ast.Assign):
            bound_before += [t.id for t in ast.walk(s.targets[0]) if isinstance(t, ast.Name)]
        if not isinstance(s, PY_ALLOWED_STMTS):
            rep.fail(w, "L23", f"statement kind {type(s).__name__} (straight-line programs only"
                     f"{'; a search loop only in an op lane, STYLE §4.3' if isinstance(s, (ast.While, ast.For)) else ''})")
        if isinstance(s, ast.Assign):
            if len(s.targets) != 1 or not isinstance(s.targets[0], (ast.Name, ast.Tuple)):
                rep.fail(w, "L23", f"assignment target must be one name or one tuple of names: {ast.unparse(s)!r}")
    prints = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print"]
    last = stmts[-1] if stmts else None
    if len(prints) != 1 or not (isinstance(last, ast.Expr) and last.value is prints[0]):
        rep.fail(w, "L24", "exactly one print(...) call, and it is the last statement")
    elif prints[0].keywords or any(isinstance(a, ast.Starred) for a in prints[0].args):
        rep.fail(w, "L24", "print takes positional arguments only: no keywords, no `*`")
    elif len(prints[0].args) != 1 and not (rec.typ == "decimals" and len(prints[0].args) >= 2):
        rep.fail(w, "L24", "print takes exactly one positional argument (two or more only for the numerals of type "
                 "`decimals`, STYLE §4.4)")
    for s in stmts[n_imp:-1]:
        if isinstance(s, ast.Expr):
            rep.fail(w, "L24", f"expression statement other than the final print: {ast.unparse(s)!r}")
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            rep.fail(w, "L25", "f-string (output formatting is banned)")
        if isinstance(node, ast.Call):
            fn = node.func
            name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
            if isinstance(fn, ast.Name) and name in PY_BANNED_CALLS:
                rep.fail(w, "L25", f"banned call {name}()")
            # R-9 (S3-DEC): `.normalize()` is no longer banned: it strips a Decimal sum's or product's trailing
            # zeros to the scale the DSL writes (13.0 -> 13); `.quantize()` rounds, and stays banned
            if isinstance(fn, ast.Attribute) and name in {"format", "join", "quantize", "tolist", "evalf", "n"}:
                rep.fail(w, "L25", f"banned method .{name}() (formatting or float conversion)")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) and isinstance(node.left, ast.Constant) and isinstance(node.left.value, str):
            rep.fail(w, "L25", "%-formatting")
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            rep.fail(w, "L26", f"float literal {node.value!r}")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            l, r = node.left, node.right
            if all(isinstance(x, ast.Constant) and isinstance(x.value, int) for x in (l, r)):
                rep.fail(w, "L26", f"int / int is a float: {ast.unparse(node)!r} (write Fraction(a, b))")
        if isinstance(node, (ast.Lambda, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            rep.fail(w, "L23", "lambda/def/class")
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "fractions":
            rep.fail(w, "L22", "fractions.X: write Fraction via `from fractions import Fraction`")
        if isinstance(node, ast.Name) and node.id in {"gcd", "lcm", "sqrt", "Rational", "Matrix", "symbols", "solve", "pi", "floor", "ceil", "factorial", "comb", "isqrt"}:
            if isinstance(node.ctx, ast.Load):
                rep.fail(w, "L27", f"bare library name {node.id!r} (qualify: math.{node.id} or sympy.{node.id})")
        if CFG.v2 and isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.attr in PY_FLOAT_PATH.get(node.value.id, ()):
            rep.fail(w, "L26", f"{node.value.id}.{node.attr} puts a float or a float-rounding step on the answer path")
    # L29: the program computes its answer; it never states it
    if prints and prints[0].args:
        arg = prints[0].args[0]
        leaves = list(prints[0].args) if len(prints[0].args) > 1 else (
            arg.elts if isinstance(arg, (ast.Tuple, ast.List, ast.Set)) else [arg])
        if all(isinstance(x, ast.Constant) or (isinstance(x, ast.UnaryOp) and isinstance(x.operand, ast.Constant)) for x in leaves):
            rep.fail(w, "L29", f"print argument is a constant: {ast.unparse(arg)!r}")
    qdigits = set(re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d{3})", "", rec.question)))
    try:
        gval = read_guess(rec.guess, rec.typ or "", rec.read) if rec.typ in {"int", "rational"} else None
    except Exception:
        gval = None
    if gval is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
                if node.value == gval and str(abs(node.value)) not in qdigits and abs(node.value) > 1:
                    rep.fail(w, "L29", f"the answer {node.value} is a literal in the program and not in the question")
    # L28: a bound name must be read later; a name read once must be named by the question
    assigned: list[str] = []
    unpacked: set = set()  # names bound by a tuple target (v2.1 item h): exempt from "read once"
    for s in stmts:
        if isinstance(s, ast.Assign):
            for t in ast.walk(s.targets[0]):
                if isinstance(t, ast.Name):
                    assigned.append(t.id)
                    if isinstance(s.targets[0], ast.Tuple):
                        unpacked.add(t.id)
            v = s.value.operand if isinstance(s.value, ast.UnaryOp) else s.value
            if CFG.v2 and isinstance(s.targets[0], ast.Name) and isinstance(v, ast.Constant) and type(v.value) in (int, float):
                rep.fail(w, "L28", f"`{ast.unparse(s)}` binds a numeral: a numeral is written in place at every use (§4.3, v2.1)")
    loads = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)]
    symbols = set()
    for s_ in stmts:
        if isinstance(s_, ast.Assign) and isinstance(s_.value, ast.Call) and ast.unparse(s_.value.func) == "sympy.symbols":
            symbols |= {t.id for t in ast.walk(s_.targets[0]) if isinstance(t, ast.Name)}
    for name in assigned:
        uses = loads.count(name)
        if name == "_" and name in unpacked and CFG.v2:
            continue  # an unread component of a tuple target
        if uses == 0:
            rep.fail(w, "L28", f"name {name!r} is bound and never read{' (an unread tuple component is `_`)' if name in unpacked else ''}")
        elif uses == 1 and name not in symbols and name not in unpacked and CFG.v2:
            rep.fail(w, "L28", f"name {name!r} is read once: write its value where it is used (STYLE §4.3, one rule for both tools)")
        elif uses == 1 and not CFG.v2 and not re.search(rf"(?<![A-Za-z_]){re.escape(name)}(?![A-Za-z_])", rec.question):
            rep.fail(w, "L28", f"name {name!r} is read once and the question does not name it: inline it")
    if len([a for a in assigned if a != "_"]) != len({a for a in assigned if a != "_"}):
        rep.fail(w, "L28", "a name is bound twice")
    if CFG.v2:  # v2.4 L94: every module name and member the program uses is kept by the API manifest
        for problem in API.l94_problems(body):
            rep.fail(w, "L94", problem)


def run_python_records(records: list, rep: Report, cache: "Cache") -> None:
    """Run every Python record body twice in the src sandbox
    (`tool_records.pyexec`, the executor admission and the RL stack use:
    bwrap namespaces, rlimits, process-group kill; REVIEW-2 M-5) and check
    its output (L34-L37). Fail closed: a body that already failed a static
    rule at its record is never executed (REVIEW-2 §3 row 15: an `import os;
    os.system(...)` body was caught by L22 and still ran). A sandbox that
    cannot start fails every body L51; nothing runs on the host."""
    from olympiad_data.tool_records.pyexec import ExecutorError, PyExecutor

    failed_at = {loc for loc, _, _ in rep.items}
    runnable = [r for r in records if where(r.path, r.line) not in failed_at]
    skipped = len(records) - len(runnable)
    if skipped:
        print(f"python: {skipped} record bodies NOT RUN (they failed a static rule; fail closed)", file=sys.stderr)
    if not runnable:
        return
    try:
        with PyExecutor(2) as ex:
            # the salt names the L98 seed too: an entry without its third run can never be read
            cache.add_kind("py", hashlib.sha256((f"pyexec|{ex.environment_digest}|L98 hashseed {L98_HASHSEED}").encode()).hexdigest()[:16])
            results = {b: cache.get("py", b) for b in dict.fromkeys(r.body for r in runnable)}
            todo = [b for b, v in results.items() if v is None]
            print(f"python: {len(results)} bodies, {len(todo)} to run, {len(results) - len(todo)} cached, {cache.forged} cache entries failed the MAC", file=sys.stderr)
            first, second = ex.run_many(todo), ex.run_many(todo)
        third = []
        if todo:
            with PyExecutor(2, hashseed=L98_HASHSEED) as ex2:  # after the first pool closes: at most 2 workers
                third = ex2.run_many(todo)
    except ExecutorError as exc:
        for r in runnable:
            rep.fail(where(r.path, r.line), "L51", f"Python body not run: the sandbox did not start ({exc})")
        return
    for b, x, y, h in zip(todo, first, second, third):
        runs = [{"rc": z.rc, "out": z.out, "err": z.err or z.exc} for z in (x, y)]
        value = {"runs": runs, "hashseed2": {"rc": h.rc, "out": h.out, "err": h.err or h.exc}}
        results[b] = cache.put("py", b, value) if all(z["rc"] not in ("killed", "executor_died") for z in runs + [value["hashseed2"]]) else value
    for r in runnable:
        lint_python_run(r, rep, results[r.body])


def lint_python_run(rec: Record, rep: Report, res: dict) -> None:
    w = where(rec.path, rec.line)
    a, b = res["runs"]
    if a["rc"] != 0:
        rep.fail(w, "L34", f"program exit {a['rc']}: {a['err'].strip().splitlines()[-1] if a['err'].strip() else ''}")
        return
    if a["err"]:
        rep.fail(w, "L34", f"program wrote to stderr: {a['err'][:200]!r}")
    if a["out"] != b["out"]:
        rep.fail(w, "L35", f"output differs between two fresh runs: {a['out']!r} vs {b['out']!r}")
    if CFG.v2:
        for problem in l98_problems(a["out"], res["hashseed2"]["rc"], res["hashseed2"]["out"]):
            rep.fail(w, "L98", problem)
    typ = rec.typ or ""
    try:
        printed = read_stdout(a["out"], typ)
    except ValueError_ as exc:
        rep.fail(w, "L36", f"stdout unreadable: {exc}")
        return
    try:
        guessed = read_guess(rec.guess, typ, rec.read)
    except ValueError_ as exc:
        rep.fail(w, "L37", f"guess unreadable: {exc}")
        return
    if not same(guessed, printed, typ):
        rep.fail(w, "L36", f"printed value {a['out'].strip()!r} != guess {rec.guess!r} under type {typ}")
    elif CFG.v2 and not same_form(guessed, printed, typ):
        rep.fail(w, "L95", f"printed {a['out'].strip()!r} is the guess {rec.guess!r} in another form: the box must transcribe the print (§7.3)")


def l98_problems(out: str, rc2, out2: str) -> list:
    """STYLE L98 (Spec 03 §3.5, 2026-09-30): the `<tool_response>` is the program's
    stdout, which the model learns to predict, so it must not depend on the
    hash seed, and every printed set display (and every dict display's keys)
    must be in sorted order (`hash_scan.set_displays`: natural order or
    sympy's `default_sort_key` order). `out` is the stdout at the pyexec seed
    (0), `rc2`/`out2` the run under `L98_HASHSEED`."""
    probs = []
    if rc2 != 0:
        probs.append(f"exits {rc2} under PYTHONHASHSEED={L98_HASHSEED} (exit 0 under 0)")
    elif out2 != out:
        probs.append(f"stdout depends on the hash seed: {out.strip()[:70]!r} at PYTHONHASHSEED=0, {out2.strip()[:70]!r} at {L98_HASHSEED}; print sorted(...) or a sympy.FiniteSet")
    probs += display_problems(out, dicts=True)
    return probs


# ---------------------------------------------------------------- lean checks

def lean_signature(body: str) -> tuple[int, str] | None:
    for i, line in enumerate(body.split("\n")):
        if line.startswith("theorem "):
            return i, line
    return None


def split_statement(sig: str) -> str:
    """The statement part of `theorem t <binders> : <statement> := by`."""
    s = sig[len("theorem t"):]
    if s.endswith(" := by"):
        s = s[: -len(" := by")]
    depth = 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth -= 1
        elif depth == 0 and s.startswith(" : ", i):
            return s[i + 3:]
        i += 1
    return s


def lint_lean_static(rec: Record, rep: Report) -> None:
    w = where(rec.path, rec.line)
    lines = rec.body.split("\n")
    if lines[0] != "import Mathlib":
        rep.fail(w, "L40", "line 1 must be `import Mathlib`")
    need = sorted({ns for glyph, ns in LEAN_NOTATION_OPEN.items() if glyph in rec.body})
    want_open = f"open {' '.join(need)}" if need else None
    idx = 1
    if want_open:
        if len(lines) < 2 or lines[1] != want_open:
            rep.fail(w, "L43", f"line 2 must be `{want_open}` (notation used: {need})")
        idx = 2
    elif len(lines) > 1 and lines[1].startswith("open"):
        rep.fail(w, "L43", f"`{lines[1]}` opens a namespace for no notation in the table")
    for j, line in enumerate(lines[1:], 2):
        if line.startswith("import"):
            rep.fail(w, "L40", f"second import on line {j}")
        if line.startswith("open") and j != 2:
            rep.fail(w, "L43", f"open on line {j}")
    sig = lean_signature(rec.body)
    if sig is None or sig[0] != idx:
        rep.fail(w, "L41", f"line {idx + 1} must start the one declaration `theorem t ...`")
        return
    si, sline = sig
    if not re.match(r"^theorem t[ (:]", sline) or not sline.endswith(" := by"):
        rep.fail(w, "L41", "signature must be one line: `theorem t <binders> : <statement> := by`")
    tactic_lines = lines[si + 1:]
    if not tactic_lines:
        rep.fail(w, "L42", "no tactic lines")
    for j, line in enumerate(tactic_lines, si + 2):
        if not line.startswith("  ") or line.strip() == "":
            rep.fail(w, "L42", f"tactic line {j} must be indented by at least 2 spaces and non-blank")
        indent = len(line) - len(line.lstrip(" "))
        if indent % 2:
            rep.fail(w, "L42", f"tactic line {j} indent {indent} is odd")
        if "\t" in line or line != line.rstrip():
            rep.fail(w, "L42", f"tab or trailing space on line {j}")
        if LEAN_DECL.match(line.strip()) and not line.strip().startswith(("open",)):
            rep.fail(w, "L41", f"a second declaration or command on line {j}")
    for pat, what in LEAN_BANNED_TOKENS:
        if re.search(pat, rec.body):
            rep.fail(w, "L44", f"banned: {what}")
    for name in LEAN_BARE_BANNED:
        if re.search(rf"(?<![\w.'`]){name}\b(?![.'])", rec.body):
            rep.fail(w, "L47", f"bare library name {name!r} (qualify it: Real.{name}, Nat.{name}, ...)")
    for m in re.finditer(r"(?<![\w.])(h[A-Za-z][A-Za-z0-9']*)(?![\w.])", rec.body):
        tok = m.group(1)
        if tok in {"have", "hint"}:
            continue
        rep.fail(w, "L45", f"hypothesis name {tok!r} (hypotheses are h1, h2, ... in order of introduction)")
        break
    lint_lean_binders(rec.body, sline, w, rep)
    stmt = split_statement(sline)
    kind = rec.header.get("kind")
    if CFG.v2:
        lint_lean_forms(rec, sline, stmt, tactic_lines, w, rep)
    if kind == "polarity" and not CFG.v2:
        pol = rec.header.get("polarity")
        if pol not in {"pos", "neg"}:
            rep.fail(w, "L55", "polarity record needs `polarity: pos|neg`")
        elif (pol == "neg") != stmt.lstrip().startswith("¬"):
            rep.fail(w, "L55", f"polarity {pol} but the statement {'does' if stmt.lstrip().startswith('¬') else 'does not'} start with ¬")
    holes = rec.holes
    if kind == "value":
        if not holes:
            rep.fail(w, "L54", "value record has no hole: the lane needs `hole-type:` and a guess its `type:`/`read:` reads (P-C)")
        for h in holes:
            if h not in stmt:
                rep.fail(w, "L54", f"hole {h!r} does not occur in the statement")
    if kind == "claim":
        # §5.3 (v2.2, W2D): a claim value sits in the stated type of a `have hN : <fact>` line
        # or of a typed `obtain <pattern> : <fact> :=` line (`obtain ⟨m, h2⟩ : ∃ m, … := …`).
        # Spec 03 F-1 (maintainer ruling 2026-10-05): or in the statement, which then states the
        # evaluated target the answer names (24.17 `21609 ∣ n ^ 2`).
        facts = [stmt] + [claim_fact(l) for l in tactic_lines]
        facts = [f for f in facts if f is not None]
        for h in holes:
            if not any(re.search(rf"(?<![\w.]){re.escape(h)}(?![\w.])", f) for f in facts):
                rep.fail(w, "L54", f"claim hole {h!r} occurs in neither the statement nor the stated type of a `have` or typed `obtain` line")
    if holes and kind in {"value", "claim"} and rec.typ:
        try:
            hv = [lean_hole_value(h) for h in holes]
            hv_val = hv[0] if len(hv) == 1 else tuple(hv)
            gv = read_guess(rec.guess, rec.typ, rec.read)
            if not same(gv, hv_val, rec.typ):
                rep.fail(w, "L54", f"hole value {holes} != guess {rec.guess!r}")
        except ValueError_ as exc:
            rep.fail(w, "L54", f"hole or guess unreadable: {exc}")


_CLAIM_FACT = re.compile(r"^\s*(?:have h\d+|obtain \S.*?) : (.+?)(?: := .*| := by)?$")


def claim_fact(line: str) -> str | None:
    """The stated type of a `have hN : <fact> := …` or typed `obtain <pattern> : <fact> := …` line (§5.3), else None."""
    s = line.strip()
    if not (s.startswith("have h") or s.startswith("obtain ")):
        return None
    m = _CLAIM_FACT.match(s)
    return m.group(1) if m else None


T_CRT_LHS = re.compile(r"^∀ (\w+) : ([ℕℤ]), ")


def lint_lean_forms(rec: Record, sline: str, stmt: str, tactic_lines: list, w: str, rep: Report) -> None:
    """STYLE.md §5.6 (REVIEW-1 M-6, M-7, m-3, m-7): one statement form per
    recurring concept, the inline-once rule for named objects, claim guesses
    grounded in the body, `.1`/`.2` for projections."""
    # M-6: congruences are `%` equalities; T-CRT is over ℕ; a congruence system is T-CRT, not `¬ ∃`
    if "[MOD" in sline or "[ZMOD" in sline:
        rep.fail(w, "L49", "a congruence is written `x % m = r`, not `≡ [MOD m]` (§5.6 T-CRT; 20 tokens shorter, `omega` closes it)")
    if re.search(r"↔ \w+ % ", stmt) and stmt.startswith("∀ ") and not re.match(r"^∀ \w+ : ℕ, ", stmt):
        rep.fail(w, "L49", "T-CRT quantifies over ℕ (`∀ x : ℕ`): over ℤ the modulus is pinned only up to sign")
    if re.match(r"^¬ ?\(?∃ \w+ : [ℕℤ], .*%.*∧.*%", stmt):
        rep.fail(w, "L49", "a congruence system with no solution is T-CRT `∀ x : ℕ, <system> ↔ False` (verdict last), not `¬ ∃`")
    # M-6, v2.1 item k: the set of an extremum is the image `f '' D` (or
    # `Set.range f`) of a bound one-variable function f, else a set-builder of
    # attained values whose candidate variable is `v` or the question's name
    binders, _ = LN.split_signature(sline)
    funcs = set()
    for g in _split_binders(binders):
        m = re.fullmatch(r"\(([\w ]+) : ([^()]+ → [^()]+)\)", g)
        if m and "→" in m.group(2) and m.group(2).count("→") == 1:
            funcs |= set(m.group(1).split())
    for m in re.finditer(r"\bIs(?:Least|Greatest|LUB|GLB) (\S)", stmt):
        rest = stmt[m.start(1):]
        if m.group(1) == "(":
            # v2.2 (W-PM F-18): an explicit finite set filled from a parts run
            # cannot ascribe its first element, so it ascribes the whole set
            if re.match(r"\(\{[^{}|]*\} : Set [^()]+\)", rest):
                continue
            im = re.match(r"\((\w+) '' |\(Set\.range (\w+)\)", rest)
            f = im and (im.group(1) or im.group(2))
            if not f or f not in funcs:
                rep.fail(w, "L49", "an extremum set in parentheses is `(f '' D)`, `(Set.range f)` with `f` a bound one-variable function, or an explicit finite set `({a, b, ...} : Set T)`; any other set is a set-builder `{v : T | ...}` (§5.6)")
        elif m.group(1) == "{":
            sm = re.match(r"\{(\w+) : [^|]+\| ∃ (\w+) : [^,]+, (?:\2 ∈ [^∧]+ ∧ )?\1 = (\w+) \2\}", rest)
            if sm and sm.group(3) in funcs:
                rep.fail(w, "L49", f"`{sm.group(0)}` is the image of the bound function `{sm.group(3)}`: write `{sm.group(3)} '' D` (or `Set.range {sm.group(3)}` with no domain), 21 tokens shorter (§5.6, v2.1)")
        else:
            rep.fail(w, "L49", "the set of an IsLeast/IsGreatest/IsLUB/IsGLB is a set-builder `{v : T | ...}` or the image `(f '' D)` of a bound function (§5.6)")
    for m in re.finditer(r"\bIs(?:Least|Greatest|LUB|GLB) \{(\w+) :", stmt):
        name = m.group(1)
        if name != "v" and not re.search(rf"(?<![A-Za-z_]){re.escape(name)}(?![A-Za-z_])", rec.qtext or rec.question):
            rep.fail(w, "L49", f"the candidate variable `{name}` is neither `v` nor a name the question writes (§5.6)")
    # v2.1 item l: a gated modular value is `<gate> ∧ e % m = r`, its rejection `¬ ∃ r : ℕ, <gate> ∧ e % m = r`
    if re.search(r"\.filter \(fun (\w+) : ℕ => Nat\.(?:Coprime|Prime) [^∧]*∧ [^=]*% [^=]*= \1\)", stmt):
        rep.fail(w, "L49", "a gated modular value is `Nat.Coprime b m ∧ b ^ e % m = r` and its rejection `¬ ∃ r : ℕ, Nat.Coprime b m ∧ b ^ e % m = r`, not a `Finset.filter` over the residues (§5.6, 22-37 tokens shorter)")
    # v2.2 W2F: the points of a domain with a property are the separation form `{x ∈ D | p x}`
    sep = re.search(r"\{(\w+) : [^|{}]+ \| \1 ∈ ", stmt)
    if sep:
        rep.fail(w, "L49", f"`{sep.group(0)}…`: a subset of a domain is the separation form `{{{sep.group(1)} ∈ D | …}}` (§5.6, 7 tokens shorter)")
    # m-7 companion: one projection spelling
    if re.search(r"\.mpr?\b", rec.body):
        rep.fail(w, "L49", "write `.1`/`.2`, not `.mp`/`.mpr` (same or fewer tokens, one spelling for ∧ and ↔)")
    # M-7: a named object used once is inlined
    binders, _ = LN.split_signature(sline)
    for h, x, v in re.findall(r"\((h\d+) : (\w+) = ((?:[^()]|\([^()]*\))+)\)", sline):
        if not re.search(r"\((?:\w+ )*" + re.escape(x) + r"(?: \w+)* : ", sline):
            continue
        if re.fullmatch(r"-?\d+(?:\.\d+)?|\(-?\d+(?:\.\d+)? : [^()]+\)", v.strip()):
            rep.fail(w, "L68", f"`{x}` is bound to the numeral {v}: a numeral is written in place at every use (§4.3, v2.1)")
            continue
        rest = sline.replace(f" ({h} : {x} = {v})", "", 1)
        uses = len(re.findall(r"(?<![\w.!₂])" + re.escape(x) + r"(?![\w])", rest)) - 1
        if uses == 1:
            rep.fail(w, "L68", f"`{x}` is used once in the signature: write `{v}` there, with no binder, hypothesis or subst (§5.2)")
    # m-3/B-3, REVIEW-2 M-10: a claim's guess is grounded in the statement or
    # in the stated type of a `have`/typed `obtain` (§5.3, W2D), never in other
    # tactic text. A `have` that grounds the guess must be used: the record's
    # Lean run fails one the proof does not need (`claim_ablations`, L58).
    if rec.header.get("kind") == "claim":
        fact_lines = [ln for ln in tactic_lines if claim_fact(ln)]
        have = set(LN.lean_numbers(sline)) | {n for ln in fact_lines for n in LN.lean_numbers(ln)} | {"0", "1"}
        # read the guess like a question: `{0,1,8}` is three numbers, `2,821` is one or two (both readings kept)
        for qn in LN.question_numbers(rec.guess):
            if not qn.found_in(have):
                rep.fail(w, "L58", f"claim guess {rec.guess!r} has {qn.text}, which neither the statement nor a `have`/typed `obtain` line holds (REVIEW-2 M-10)")


PROOF_NAME = re.compile(r"^(h\d+|ih|_|⟨.*⟩)$")


def _split_binders(text: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch in "(⟨[{":
            depth += 1
        elif ch in ")⟩]}":
            depth -= 1
        if ch == " " and depth == 0:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def lint_lean_binders(body: str, sline: str, w: str, rep: Report) -> None:
    """L46 (STYLE §5.2): data binders carry their type; proof binders do not."""
    for m in re.finditer(r"\bfun ((?:[^=]|=(?!>))+?) =>", body):
        group = m.group(1).strip()
        if re.fullmatch(r"[^():]+ : .+", group):  # fun x y : T =>
            continue
        for b in _split_binders(group):
            if b.startswith("(") and ":" in b:
                continue
            if PROOF_NAME.match(b):
                continue
            rep.fail(w, "L46", f"untyped data binder {b!r} in `fun {group} =>` (write `fun ({b} : T)` or `fun {b} : T =>`)")
            break
    for m in re.finditer(r"([∀∃]) ([^,]+?),", sline):
        group = m.group(2).strip()
        if ":" in group or re.search(r"[∈<>≤≥∉⊆]", group):
            continue
        rep.fail(w, "L46", f"untyped statement binder `{m.group(1)} {group},` (binder-predicate forms `∈ S`, `< e` are exempt)")


# Lean 4.31 tags most messages: `error(lean.synthInstanceFailed): ...`. The tag is optional here;
# a regex without it silently dropped every tagged error (found while building v2, 2026-09-26).
LEAN_MSG = re.compile(r"^\S+\.lean:(\d+):(\d+): (error|warning|info)(?:\(([^)]*)\))?: (.*)$")
LEAN_AXIOMS = re.compile(r"^'([^']+)' (depends on axioms: \[(.*)\]|does not depend on any axioms)")
LEAN_MS = re.compile(r"^lean_check: lean_ms=(\d+)$", re.M)


def parse_lean_output(out: str) -> dict:
    msgs, axioms, by_name, cur = [], None, {}, None
    for line in out.split("\n"):
        m = LEAN_MSG.match(line)
        if m:
            cur = {"line": int(m.group(1)), "sev": m.group(3), "tag": m.group(4) or "", "text": m.group(5)}
            msgs.append(cur)
            continue
        am = LEAN_AXIOMS.match(line)
        if am:
            got = [a.strip() for a in am.group(3).split(",")] if am.group(3) else []
            by_name[am.group(1)] = got
            if am.group(1) == "t":
                axioms = got
            cur = None
            continue
        if line.startswith("lean_check: "):
            cur = None
            continue
        if cur is not None:
            cur["text"] += "\n" + line
    return {"msgs": msgs, "axioms": axioms, "by_name": by_name}


def run_lean(body: str, host: str | None = None) -> dict:
    """Run one body through lean_check.sh. The result carries `lean_ms`, the
    wall time of `lake env lean` alone (None when Lean never started)."""
    with tempfile.NamedTemporaryFile("w", suffix=".lean", delete=False) as f:
        f.write(body + "\n")
        path = f.name
    env = dict(os.environ)
    if host:
        env["OLYMPIAD_LEAN_HOST"] = host
    try:
        p = subprocess.run([str(LEAN_CHECK), path], capture_output=True, text=True, timeout=900, env=env)
        out = p.stdout + p.stderr
        ms = LEAN_MS.search(out)
        return {"rc": p.returncode, "out": out, "lean_ms": int(ms.group(1)) if ms else None}
    except subprocess.TimeoutExpired:
        return {"rc": "timeout", "out": "lean_check exceeded 900 s", "lean_ms": None}
    finally:
        os.unlink(path)


def lean_ran(res: dict) -> tuple[bool, str]:
    """REVIEW-1 B-4: a result is evidence only when Lean itself ran and spoke.

    Ran: exit 0 with a `#print axioms` line, or exit 1 with at least one
    `<file>.lean:<line>:` message. Everything else (ssh failure 255, the 180 s
    cap 124, the 900 s local timeout, exit 1 with no Lean message) is NOT RUN:
    never cached, never counted as a rejection, and the lint run fails (L51)."""
    rc = res.get("rc")
    parsed = parse_lean_output(res.get("out", ""))
    if rc == 0 and parsed["by_name"]:
        return True, "ok"
    if rc == 1 and parsed["msgs"]:
        return True, "ok"
    tail = res.get("out", "").strip().splitlines()[-1:] or [""]
    return False, f"Lean did not run (exit {rc}): {tail[0][:200]}"


def lean_verdict(res: dict, names: tuple = ("t",)) -> tuple[bool, str]:
    """Kernel check of every theorem in `names` (STYLE.md §5.5)."""
    ran, why = lean_ran(res)
    if not ran:
        return False, why
    parsed = parse_lean_output(res["out"])
    if res["rc"] != 0:
        errs = [f"line {m['line']}: " + m["text"].split("\n")[0] for m in parsed["msgs"] if m["sev"] == "error"]
        return False, f"exit {res['rc']}: {errs[:2] or res['out'][-300:]}"
    errs = [m for m in parsed["msgs"] if m["sev"] == "error"]
    if errs:
        return False, f"error at line {errs[0]['line']}: {errs[0]['text'][:200]}"
    bad_warn = [m for m in parsed["msgs"] if m["sev"] == "warning" and not m["text"].startswith("Variable name `")]
    if bad_warn:
        return False, f"warning other than an unused variable: {bad_warn[0]['text'].splitlines()[0][:200]}"
    for name in names:
        ax = parsed["by_name"].get(name)
        if ax is None:
            return False, f"no `#print axioms {name}` output (the theorem was not found)"
        extra = set(ax) - ALLOWED_AXIOMS
        if extra:
            return False, f"theorem {name}: axioms outside the allowed set: {sorted(extra)}"
    return True, "ok"


def decl_ranges(text: str) -> dict:
    """{theorem name: (first line, last line)}, 1-based, of a Lean file."""
    lines = text.split("\n")
    starts = [(i + 1, m.group(1)) for i, l in enumerate(lines) if (m := re.match(r"^theorem (\S+)", l))]
    out = {}
    for j, (ln, name) in enumerate(starts):
        end = starts[j + 1][0] - 1 if j + 1 < len(starts) else len(lines)
        out[name] = (ln, end)
    return out


def theorem_ok(res: dict, text: str, name: str) -> tuple[bool, str]:
    """Kernel check of ONE theorem of a multi-theorem job: no error or
    non-unused-variable warning inside its lines, and its axioms allowed."""
    ran, why = lean_ran(res)
    if not ran:
        return False, why
    rng = decl_ranges(text).get(name)
    if rng is None:
        return False, f"theorem {name} is not in the job"
    parsed = parse_lean_output(res["out"])
    for m in parsed["msgs"]:
        if rng[0] <= m["line"] <= rng[1]:
            if m["sev"] == "error":
                return False, f"line {m['line'] - rng[0] + 1} of {name}: {m['text'].splitlines()[0][:200]}"
            if m["sev"] == "warning" and not m["text"].startswith("Variable name `"):
                return False, f"{name}: warning {m['text'].splitlines()[0][:200]}"
    ax = parsed["by_name"].get(name)
    if ax is None:
        return False, f"no `#print axioms {name}` output"
    extra = set(ax) - ALLOWED_AXIOMS
    if extra:
        return False, f"{name}: axioms outside the allowed set: {sorted(extra)}"
    return True, "ok"


def first_error_line(res: dict) -> int | None:
    errs = [m for m in parse_lean_output(res.get("out", ""))["msgs"] if m["sev"] == "error"]
    return errs[0]["line"] if errs else None


# ---------------------------------------------------------------- cache

def _private_dir(path: Path) -> Path:
    """`path`, created with mode 0700; refused when another user owns it or
    group/other can reach it (a shared directory lets anyone forge entries)."""
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    st = path.stat()
    if st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise SystemExit(f"cache directory {path} must be owned by uid {os.getuid()} with mode 0700 (REVIEW-2 M-11); it is uid {st.st_uid} mode {oct(st.st_mode & 0o777)}")
    return path


def cache_key() -> bytes:
    """The HMAC key: 32 random bytes in CACHE_KEY (mode 0600), created once."""
    _private_dir(CACHE_KEY.parent)
    try:
        fd = os.open(CACHE_KEY, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        pass
    else:
        with os.fdopen(fd, "wb") as f:
            f.write(os.urandom(32))
    st = CACHE_KEY.stat()
    if st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise SystemExit(f"cache key {CACHE_KEY} must be owned by uid {os.getuid()} with mode 0600 (REVIEW-2 M-11)")
    key = CACHE_KEY.read_bytes()
    if len(key) != 32:
        raise SystemExit(f"cache key {CACHE_KEY} is {len(key)} bytes, not 32: delete it to make a new one")
    return key


class Cache:
    """Results keyed by body and salted by everything that can change them
    (REVIEW-1 M-11): Lean by lean_check.sh and the remote toolchain, lake
    manifest and Mathlib revision; Python by the interpreter and sympy
    versions and the venv path. A result that did not run is never stored.

    REVIEW-2 M-11: every entry is `{"value": ..., "mac": HMAC-SHA256(key,
    salt, kind, body, value)}`. An entry whose MAC does not verify (forged,
    edited, or written under another key or salt) counts as a miss and is
    re-run; `forged` counts them for the run's log."""

    def __init__(self, root: Path | None, lean_env: str | None) -> None:
        import sympy

        self.root = _private_dir(root) if root else None
        self.key = cache_key() if root else b""
        self.forged = 0
        py = f"{sys.version}|sympy {sympy.__version__}|{VENV_PY.resolve().as_posix()}"
        self.salts = {
            "py": hashlib.sha256(py.encode()).hexdigest()[:16],  # replaced by the sandbox digest when it runs
            "lean": hashlib.sha256(LEAN_CHECK.read_bytes() + (lean_env or "").encode()).hexdigest()[:16] if lean_env else None,
        }

    def add_kind(self, kind: str, salt: str) -> None:
        """Another kind of entry (the L86 probes) under its own salt."""
        self.salts[kind] = salt

    def _salt(self, kind: str) -> str | None:
        return self.salts.get(kind)

    def _path(self, kind: str, body: str) -> Path | None:
        salt = self._salt(kind)
        if not self.root or salt is None:
            return None
        h = hashlib.sha256((salt + kind + "\0" + body).encode()).hexdigest()
        return self.root / f"{kind}-{h}.json"

    def _mac(self, kind: str, body: str, value) -> str:
        import hmac

        msg = "\0".join([self._salt(kind) or "", kind, body, json.dumps(value, sort_keys=True)]).encode()
        return hmac.new(self.key, msg, hashlib.sha256).hexdigest()

    def get(self, kind: str, body: str):
        import hmac

        p = self._path(kind, body)
        if not (p and p.exists()):
            return None
        try:
            entry = json.loads(p.read_text())
            value, mac = entry["value"], entry["mac"]
        except (ValueError, KeyError, TypeError):
            self.forged += 1
            return None
        if not hmac.compare_digest(mac, self._mac(kind, body, value)):
            self.forged += 1
            return None
        return value

    def put(self, kind: str, body: str, value):
        p = self._path(kind, body)
        if p and not (kind == "lean" and not lean_ran(value)[0]):
            tmp = p.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(json.dumps({"value": value, "mac": self._mac(kind, body, value)}))
            tmp.replace(p)
        return value


def lean_env() -> tuple[str | None, str]:
    """The remote toolchain identity, or (None, why) when the host is down."""
    try:
        p = subprocess.run([str(LEAN_CHECK), "--env"], capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return None, "lean_check.sh --env timed out"
    if p.returncode != 0 or "mathlib=" not in p.stdout:
        return None, (p.stderr.strip().splitlines() or [f"exit {p.returncode}"])[-1]
    return p.stdout.strip(), "ok"


# ---------------------------------------------------------------- record checks

SEC8_ID = re.compile(r"^\| (?:\*\*)?([A-Z]+-[A-Za-z0-9.]+)", re.M)
CITE = re.compile(r"(?:([\w.-]+\.md) )?§8 ([A-Z]+-[A-Za-z0-9]+)")


def section8_ids(path: Path) -> set:
    """Requirement ids declared in a family file's §8 table (first cell)."""
    text = path.read_text()
    m = re.search(r"^## 8\..*?(?=^## 9\.|\Z)", text, re.S | re.M)
    return set(SEC8_ID.findall(m.group(0))) if m else set()


def unresolved_citations(text: str, path: Path, sec8: dict, *, require: bool = False) -> list[str]:
    """REVIEW-1 ML5/ML7: every `§8 <id>` (or `<file>.md §8 <id>`, a sibling
    file in the same directory) names a requirement that exists."""
    out = []
    cites = CITE.findall(text)
    if require and not cites:
        out.append(f"note {text!r} cites no `§8 <id>` requirement")
    for fname, rid in cites:
        target = (path.parent / fname) if fname else path
        if target not in sec8:
            sec8[target] = section8_ids(target) if target.exists() else set()
        if rid not in sec8[target]:
            out.append(f"cites §8 {rid}{' of ' + fname if fname else ''}, which {target.name}'s §8 table does not declare")
    return out


REQUIRED_V1 = {"stage", "lane", "seed", "source", "tool", "kind", "type", "tokens"}
# v2.2 (P-C): `type`, `read` and `hole` moved to the lane block; a record header
# names the record and its instance, and nothing its lane block already says.
REQUIRED_V2 = {"stage", "lane", "seed", "source", "tool", "kind", "tokens"}
MOVED_TO_LANE = {"type", "read", "hole"}
OPTIONAL_V1 = {"read", "hole", "polarity", "note", "expect-fail"}
OPTIONAL_V2 = {"note", "expect-fail"}


def lint_record_common(rec: Record, rep: Report, sampler: Sampler, bank: dict, sec8: dict | None = None, *, dual: bool) -> None:
    w = where(rec.path, rec.line)
    h = rec.header
    tool = h.get("tool", "")
    if tool not in {"python", "lean"}:
        rep.fail(w, "L01", f"tool {tool!r} is not python or lean")
        return
    required = REQUIRED_V2 if CFG.v2 else REQUIRED_V1
    missing = required - set(h)
    extra = set(h) - required - (OPTIONAL_V2 if CFG.v2 else OPTIONAL_V1)
    if missing:
        rep.fail(w, "L01", f"header lacks {sorted(missing)}")
        return
    moved = extra & MOVED_TO_LANE if CFG.v2 else set()
    if moved:
        rep.fail(w, "L01", f"header keys {sorted(moved)} moved to the lane block in v2.2 (`type:`, `read:`; holes are derived from the guess, P-C)")
    if extra - moved:
        rep.fail(w, "L01", f"unknown header keys {sorted(extra - moved)}")
    m = RECORD_RE.match(rec.raw)
    if not m:
        rep.fail(w, "L02", "record bytes do not match `<question>\\n<|tool|>name\\n<body>\\n<|/tool|>\\n<|A|>guess<|/A|><|endoftext|>`")
        return
    rec.question, rec.tool, rec.body, rec.guess = m.group("q"), m.group("tool"), m.group("body"), m.group("guess")
    if rec.tool != tool:
        rep.fail(w, "L03", f"<|tool|>{rec.tool} but header tool {tool}")
    if tool not in band_tool_rule(h["stage"]):
        rep.fail(w, "L04", f"tool {tool} is not allowed in band {h['stage'].split('.')[0]} (C-10)")
    for part, text in (("question", rec.question), ("body", rec.body), ("guess", rec.guess)):
        if re.search(r"<\|[^|]*\|>", text):
            rep.fail(w, "L05", f"special token inside the {part}")
    if not rec.body or rec.body != rec.body.strip("\n") or "\n\n" in rec.body:
        rep.fail(w, "L06", "body has a blank line, or a leading or trailing newline")
    if any(l != l.rstrip() or "\t" in l for l in rec.body.split("\n")):
        rep.fail(w, "L06", "trailing whitespace or tab in the body")
    if rec.guess != rec.guess.strip() or "\n" in rec.guess or not rec.guess:
        rep.fail(w, "L07", "guess is empty, has a newline, or has surrounding whitespace")
    if "-" in rec.guess and to_render_minus(rec.guess) != rec.guess:
        rep.fail(w, "L08", f"guess has an ASCII minus; write U+2212: {to_render_minus(rec.guess)!r}")
    kind = h.get("kind")
    kinds = LEAN_KINDS_V2 if CFG.v2 else LEAN_KINDS_V1
    if tool == "python" and kind != "value":
        rep.fail(w, "L09", "python records are kind value")
    if tool == "lean" and kind not in kinds:
        rep.fail(w, "L09", f"lean kind {kind!r} not in {sorted(kinds)}")
    if not CFG.v2:
        typ = h.get("type")
        if typ not in PY_TYPES:
            rep.fail(w, "L09", f"type {typ!r} not in {sorted(PY_TYPES)}")
        if typ == "record" and not h.get("read"):
            rep.fail(w, "L09", "type record needs a `read:` pattern")
    try:
        seed = int(h["seed"])
    except ValueError:
        rep.fail(w, "L10", f"seed {h['seed']!r} is not an int")
        return
    source = h["source"]
    stage = h["stage"]
    try:
        draw = sampler.draw(stage, seed, h.get("lane"))  # keyed (stage, lane, seed): STYLE §6.5
    except Exception as exc:
        rep.fail(w, "L10", f"sampler failed for {stage} seed {seed}: {type(exc).__name__}: {exc}")
        return
    if draw["lane"] != h["lane"]:
        at = draw.get("lanes_at", [draw["lane"]])
        rep.fail(w, "L11", f"lane {h['lane']!r} but no generator of {stage} draws it at seed {seed}; the seed draws {at}")
    if CFG.v2:
        for amb in ambiguous_hyphens(draw["answer"]):
            rep.fail(w, "L08", f"the DSL answer has a hyphen the neighbour rule cannot classify ({amb!r}); STYLE §3 m-5")
    if source == "sampler":
        rec.qtext = draw["question"]
        want = expected_question(draw["question"], seed, tool, bank, dual=dual)
        if rec.question != want:
            diff = "\n".join(difflib.unified_diff(want.split("\n"), rec.question.split("\n"), "sampler", "record", lineterm="", n=0))
            what = (f"the draw's question plus the line {TOOL_IDENTIFIER[tool]!r} (a dual lane, T-012)" if dual and tool in TOOL_IDENTIFIER
                    else "the draw's question, with no phrase or tool identifier (R-10; only a dual lane names its tool, T-012)")
            rep.fail(w, "L12", f"question is not {what}:\n{diff}")
        want_guess = to_render_minus(draw["answer"])
        if rec.guess != want_guess:
            rep.fail(w, "L13", f"guess {rec.guess!r} != the DSL answer in DSL notation {want_guess!r}")
    elif source == "beside":
        if rec.question == expected_question(draw["question"], seed, tool, bank, dual=dual) and rec.guess == to_render_minus(draw["answer"]):
            rep.fail(w, "L14", "beside record equals the old stage's record: nothing was corrected")
        stripped = strip_phrase(rec.question, seed, tool, bank, dual=dual)
        if stripped is None and CFG.v2:
            rep.fail(w, "L12", f"a dual-lane beside question does not end with the line {TOOL_IDENTIFIER.get(tool)!r} (T-012)")
        elif stripped is None:
            phrase, suffix = phrase_of(seed, tool, bank)
            rep.fail(w, "L14", f"beside question does not carry the seed's phrase {phrase!r} as a {'suffix' if suffix else 'prefix'}")
        rec.qtext = stripped or rec.question
        if not h.get("note"):
            rep.fail(w, "L14", "beside record needs `note:` naming the §8 requirement it satisfies")
        elif CFG.v2 and sec8 is not None:
            for bad in unresolved_citations(h["note"], rec.path, sec8, require=True):
                rep.fail(w, "L14", bad)
        if CFG.v2:
            for err in NT.notation_errors(rec.guess):
                rep.fail(w, "L19", f"beside guess {rec.guess!r}: {err} (canonical sibling notation, STYLE §3.1)")
    else:
        rep.fail(w, "L15", f"source {source!r} is not sampler or beside")
    n = sampler.count(rec.raw)
    if str(n) != h["tokens"]:
        rep.fail(w, "L17", f"tokens: {h['tokens']} but the record counts {n}")
    rec.key = f"{stage}/{seed}/{source}"
    rec.header["_tokens"] = n


# ---------------------------------------------------------------- lanes (v2)

def resolve_record(rec: Record, lanes: dict, rep: Report) -> None:
    """v2.2 (P-C): the record's outcome, answer typing and holes come from its
    lane block. The outcome is the verdict label the guess names, else the
    value (or claim) outcome; `type:`/`read:` are the block's; the holes are
    the guess read with them, rendered as Lean literals (`LN.derive_holes`).
    The header `kind:` must name the same outcome (L09)."""
    if not CFG.v2:
        rec.typ, rec.read = rec.header.get("type"), rec.header.get("read")
        rec.holes = [x.strip() for x in rec.header.get("hole", "").split(" ; ") if x.strip()]
        return
    tool = rec.header.get("tool")
    lane = lanes.get((rec.header.get("stage"), rec.header.get("lane"), tool))
    if lane is None or not rec.guess:
        return
    w = where(rec.path, rec.line)
    rec.outcome = LN.outcome_of(lane, rec.guess)
    if lane.is_op_lane:  # §8.5: `type:` is optional in an op lane; the selected op's comparator type applies
        try:
            rec.typ, rec.read = OC.outcome_typing(lane, rec.qtext or rec.question, rec.outcome, rec.guess)
        except OC.CompileError as exc:
            rep.fail(w, "L99", f"no op line types this record: {exc}")
            return
    else:
        rec.typ, rec.read = LN.outcome_typing(lane, rec.outcome, rec.guess)
    if rec.typ is None:
        rep.fail(w, "L67", f"lane block {lane.get('stage')} {lane.get('lane')} declares no `type:` for the outcome {rec.outcome}")
    want = "value" if tool == "python" else LN.outcome_kind(rec.outcome)
    if rec.header.get("kind") != want:
        rep.fail(w, "L09", f"kind {rec.header.get('kind')!r} but the guess is the lane's {rec.outcome} outcome, kind {want}")
    if tool == "lean" and LN.has_holes(lane, rec.outcome):
        try:
            rec.holes = LN.derive_holes(lane, rec.guess)
        except LN.FillError as exc:
            rep.fail(w, "L54", f"the holes cannot be derived from the guess with the lane's type/read/hole-type: {exc}")



def _banned_in_tactics(lines: list, what: str, rule: str, w: str, rep: Report) -> None:
    """The L44 banned tokens in lint-artifact tactic text (u, refute, witness).
    `#k`, `##k`, `#(k)`, `#qN`, `?k` are template slots, not Lean `#` commands,
    so they are stripped first (v2.1, item 11: the orchestrator's L57 patch,
    extended to refute and witness)."""
    for line in lines:
        unslotted = LN._SLOT.sub(" ", LN._COMPUTED.sub(" ", line))
        for pat, name in LEAN_BANNED_TOKENS:
            if re.search(pat, unslotted):
                rep.fail(w, rule, f"{what} uses banned {name}: {line.strip()[:80]!r}")


def lint_lane_block(lane: "LN.Lane", rep: Report) -> None:
    """L67, L57, L56, L66, L59: a lane block is well formed (STYLE.md §8.4)."""
    w = where(lane.path, lane.line)
    for e in lane.errors:
        if e not in lane.bind_errors and e not in lane.op_errors:  # bind errors are L82 (lint_lane_binds), op errors L99
            rep.fail(w, "L67", e)
    for e in lane.op_errors:  # Spec 03 (STYLE §8.5): `op:`, `declare:`, `why-raw:` and the op lane's form
        rep.fail(w, "L99", e)
    if lane.is_op_lane:
        for problem in OC.static_problems(lane):  # unknown op, arity, a reference kind that never fills its parameter
            rep.fail(w, "L99", problem)
    raw = OC.raw_lane_problem(lane)
    if raw:  # Spec 03 §3.7: a raw template in a migrated family file names the op it misses
        rep.fail(w, "L100", raw)
    if lane.kernel_budget() is not None:
        for key in lane.keys:
            if key not in KERNEL_BUDGET_LANES:
                rep.fail(w, "L52", f"`kernel-budget:` raises the kernel budget of {key[0]} {key[1]}, which no ruling "
                                   f"allows (KERNEL_BUDGET_LANES: {sorted(KERNEL_BUDGET_LANES)})")
        if lane.kernel_budget()[0] <= KERNEL_BUDGET_MS:
            rep.fail(w, "L52", f"`kernel-budget:` {lane.kernel_budget()[0]} ms is not above the {KERNEL_BUDGET_MS} ms "
                               f"budget every lane has")
    tool = lane.get("tool")
    kinds = lane.kinds()
    if not lane.get("stage") or not lane.lanes:
        rep.fail(w, "L67", "lane block needs `stage:` and `lane:` (one or more lane names)")
    if len(set(lane.lanes)) != len(lane.lanes):
        rep.fail(w, "L67", f"`lane:` names a lane twice: {lane.get('lane')}")
    if tool not in {"python", "lean"}:
        rep.fail(w, "L67", f"tool {tool!r} is not python or lean")
        return
    if tool == "python":
        if lane.get("kind") not in {None, "value"}:
            rep.fail(w, "L67", "a python lane is kind value")
        if not lane.body.strip() and not lane.is_op_lane:
            rep.fail(w, "L67", "a python lane block's body (after ---) is its program template (or the block states `op:` lines, §8.5)")
        for k in ("signature", "verdict", "refute", "witness", "proof"):
            if lane.list(k):
                rep.fail(w, "L67", f"`{k}:` is a Lean key")
        if lane.get("hole-type"):
            rep.fail(w, "L67", "`hole-type:` is a Lean key")
    elif lane.is_op_lane:  # Spec 03 T-403 (§8.5): the Lean op writes the statement, its proof and the theorems beside `t`
        if not kinds or not kinds <= LEAN_KINDS_V2 or ("claim" in kinds and len(kinds) > 1):
            rep.fail(w, "L67", f"lean lane kind {lane.get('kind')!r}: one of `value`, `claim`, `verdict`, or `value verdict` (§5.3)")
        for k in ("signature", "verdict", "refute", "witness", "proof"):
            if lane.list(k):
                rep.fail(w, "L67", f"`{k}:` is a template key: in a Lean op lane the op (`ops.lean.LEAN_OPS`) writes it")
    else:
        if not kinds or not kinds <= LEAN_KINDS_V2 or ("claim" in kinds and len(kinds) > 1):
            rep.fail(w, "L67", f"lean lane kind {lane.get('kind')!r}: one of `value`, `claim`, `verdict`, or `value verdict` (§5.3)")
        if kinds & {"value", "claim"} and not lane.list("signature") and not ("value" in kinds and LN.pattern_outcomes(lane)):
            rep.fail(w, "L67", f"a {'/'.join(sorted(kinds & {'value', 'claim'}))} lane declares at least one `signature:` template")
        if "verdict" in kinds and not lane.verdicts():
            rep.fail(w, "L67", "a verdict lane declares `verdict: <label> => <signature template>` lines")
        if lane.verdicts() and "verdict" not in kinds:
            rep.fail(w, "L67", "`verdict:` lines belong to a lane whose kind includes `verdict`")
        if kinds == {"verdict"} and lane.list("signature"):
            rep.fail(w, "L67", "a verdict lane states its templates in `verdict:` lines, not `signature:` (a value outcome makes it `kind: value verdict`)")
        if "value" in kinds:
            if not lane.get("hole-type"):
                rep.fail(w, "L57", "a value lane declares `hole-type:` (one Lean type per hole, ` ; `-separated)")
            if not lane.body.strip():
                rep.fail(w, "L57", "a value lane carries its uniqueness proof after `---` (STYLE §5.4): none is declared")
        elif lane.body.strip():
            rep.fail(w, "L67", f"only a value lane has a body (the uniqueness proof); this lane is {lane.get('kind')} (a verdict or claim lane's non-vacuity proof is `witness:`)")
        if kinds == {"value", "verdict"} and lane.list("signature") and LN.VALUE_OUTCOME not in lane.refutes():
            rep.fail(w, "L56", f"a value+verdict lane refutes its value outcome at a verdict instance: `refute: {LN.VALUE_OUTCOME} => <tactic>` (§5.3)")
        for label in lane.refutes():
            if label != LN.VALUE_OUTCOME and fold_dashes(label).strip() not in {fold_dashes(k).strip() for k in lane.verdicts()}:
                rep.fail(w, "L56", f"`refute: {label} =>` names no outcome of the lane's table")
        # surfaces (v2.1, item e): every outcome lists one template or one per surface
        n_surf = LN.surfaces(lane)
        outcomes = {**{f"verdict {k}": v for k, v in lane.verdicts().items()}, **({"signature": lane.list("signature")} if lane.verdicts() and lane.list("signature") else {})}
        for name, tmpls in outcomes.items():
            if len(tmpls) not in {1, n_surf}:
                rep.fail(w, "L67", f"{name} lists {len(tmpls)} templates; with {n_surf} question surfaces every outcome lists 1 or {n_surf} (the i-th template of each outcome is surface i, §8.4.1)")
        for line in lane.body.split("\n") if lane.body.strip() else []:
            if not line.startswith("  ") or line != line.rstrip() or "\t" in line:
                rep.fail(w, "L57", f"uniqueness proof line {line!r}: indent by 2 spaces, no trailing space")
        _banned_in_tactics(lane.body.split("\n") if lane.body.strip() else [], "uniqueness proof", "L57", w, rep)
        for label, lines in lane.refutes().items():
            _banned_in_tactics(lines, f"`refute: {label}`", "L56", w, rep)
        _banned_in_tactics(lane.witness(), "`witness:`", "L56", w, rep)
        if lane.witness() and not kinds & {"verdict", "claim"}:
            rep.fail(w, "L67", "`witness:` belongs to a verdict or claim lane (a value lane's `u` already rules out vacuous hypotheses)")
        for tmpl in lane.list("signature") + [t for ts in lane.verdicts().values() for t in ts]:
            if not tmpl.startswith("theorem t") or not tmpl.endswith(" := by"):
                rep.fail(w, "L67", f"a signature template is a whole signature line `theorem t ... := by`: {tmpl[:80]!r}")
    stated = lane.list("signature") + [t for ts in lane.verdicts().values() for t in ts]
    stated += LN.python_templates(lane.body) if tool == "python" else []
    for tmpl in stated:
        if LN._COMPUTED.search(tmpl):
            rep.fail(w, "L67", f"a computed slot `{{= e}}` belongs to tactic lines only; a statement or program states question numbers and lane constants (§8.4.4): {tmpl[:80]!r}")
    for key in ("degenerate", "exclude"):
        for src in lane.list(key):
            try:
                LN.compile_predicate(src)
            except LN.PredicateError as exc:
                rep.fail(w, "L66", f"`{key}: {src}` {exc}")
    if CFG.v2:
        lint_lane_typing(lane, w, rep)
        lint_lane_binds(lane, w, rep)
        if tool == "lean":
            lint_lane_proofs(lane, w, rep)


def lint_lane_typing(lane: "LN.Lane", w: str, rep: Report) -> None:
    """v2.2 (P-C, L67): the block types its answers. One `type:` for the value
    (or claim) outcome, a `read:` when it is `record`; label outcomes are the
    Lean verdict table, or `type: <label> => label` lines in a Python block;
    `hole-type:` holds one type per hole, each renderable."""
    tool = lane.get("tool")
    plain = [t for t in lane.list("type") if " => " not in t]
    labels = [t for t in lane.list("type") if " => " in t]
    kinds = lane.kinds()
    needs_value_type = (tool == "python" and not lane.is_op_lane) or bool(kinds & {"value", "claim"} and tool != "python")
    if lane.is_op_lane and len(plain) > 1:  # §8.5: an op lane's type defaults to the op's comparator type
        rep.fail(w, "L67", f"the block declares {len(plain)} plain `type:` lines; an op lane states at most one (the op's comparator type otherwise)")
    if needs_value_type and len(plain) != 1:
        rep.fail(w, "L67", f"the block declares {len(plain)} plain `type:` lines; its value outcome has exactly one type (§7, v2.2)")
    if not needs_value_type and plain and not lane.is_op_lane:  # §8.5: an op lane may state its op's type (S3-DEC)
        rep.fail(w, "L67", "a verdict-only Lean block has no value outcome: its labels are type `label` and it declares no `type:`")
    for t in plain:
        if t.strip() not in PY_TYPES:
            rep.fail(w, "L67", f"`type: {t}` is not one of {sorted(PY_TYPES)}")
    if lane.value_type() == "record" and not lane.reads():
        rep.fail(w, "L67", "`type: record` needs a `read:` pattern")
    if lane.value_type() == "lexpr" and lane.reads():
        rep.fail(w, "L67", "`type: lexpr` reads the whole guess as a letter expression or equation (§7, v2.3); it takes no `read:` line")
    for rd in lane.reads():
        if " => " not in rd:
            rep.fail(w, "L67", f"`read: {rd}` is not `<pattern> => <template>`")
            continue
        pat, tmpl = rd.split(" => ", 1)
        dropped = sorted(set(re.findall(r"\$\d+", pat)) - set(re.findall(r"\$\d+", tmpl)), key=lambda x: int(x[1:]))
        if dropped:
            rep.fail(w, "L88", f"`read: {rd}` captures {', '.join(dropped)} and its template drops it: that part of the answer is never compared with the tool output (REVIEW-2 B-4)")
    if tool == "lean":
        for label, tmpls in lane.verdicts().items():
            for tmpl in tmpls:
                if not any(m.group("num") or m.group("arg") or m.group("qn") or m.group("run") for m in LN._SLOT.finditer(tmpl)):
                    rep.fail(w, "L89", f"verdict {label!r}: the statement `{tmpl[:80]}` has no question slot, so it does not depend on the instance and its refutation is empty (`False`, REVIEW-2 B-3 c)")
    if labels and tool == "lean" and not lane.is_op_lane:
        rep.fail(w, "L67", "a Lean template block's label outcomes are its `verdict:` labels; `type: <label> => label` is for Python blocks and Lean op lanes")
    for t in labels:
        label, typ = t.split(" => ", 1)
        # a Lean op lane has no `verdict:` table: it declares a pattern outcome (`$k` captures) as `=> pattern` (W-LA)
        want = "pattern" if tool == "lean" and lane.is_op_lane and LN.is_pattern(label) else "label"
        if typ.strip() != want:
            rep.fail(w, "L67", f"`type: {t}`: a declared {want} outcome has type {want}")
    for ht in lane.hole_types():
        try:
            LN._parse_type(ht)
        except LN.FillError as exc:
            rep.fail(w, "L67", f"`hole-type: {ht}` has no Lean literal rule: {exc}")


def _bindable_slots(lane: "LN.Lane", bind) -> set:
    """The `#k`/`##k`/`@k` slots a bind line must map: those of the program
    template it selects (Python), or of every outcome's template at its
    surface and of every tactic the record or the linter fills (Lean)."""
    if lane.get("tool") == "python":  # v2.4: the slots of every variant the line lists
        ts = LN.python_templates(lane.body)
        return set().union(*(LN.template_slot_names(ts[a]) for a in bind.variants if a < len(ts)))
    names = set()
    outcomes = ([LN.VALUE_OUTCOME] if lane.list("signature") else []) + list(lane.verdicts())
    for oc in outcomes:
        ts = LN.outcome_templates(lane, oc) if oc != LN.VALUE_OUTCOME else lane.list("signature")
        if ts:
            names |= LN.template_slot_names(ts[0] if len(ts) == 1 else ts[min(bind.surface, len(ts) - 1)])
    for oc, by in lane.proofs().items():
        for surf, lines in by.items():
            if surf is None or surf == bind.surface:
                names |= LN.template_slot_names("\n".join(lines))
    return names


def lint_lane_binds(lane: "LN.Lane", w: str, rep: Report) -> None:
    """v2.2 (P-A, L82): the `bind:` lines. Every line maps exactly the slots
    of what it selects, alt/surface are in range, one default line at most and
    it is last, and a block that has something to bind has bind lines."""
    tool = lane.get("tool")
    binds = lane.bind_lines
    for e in lane.bind_errors:
        rep.fail(w, "L82", e)
    if lane.is_op_lane:  # §8.5: the op line references the question itself; a `bind:` line there is L99
        return
    n_alt = len(LN.python_templates(lane.body)) if tool == "python" else 1
    n_surf = LN.surfaces(lane) if tool == "lean" else 1
    if not binds:
        needs = n_alt > 1 or n_surf > 1 or bool(_bindable_slots(lane, LN._DEFAULT_BIND))
        if needs:
            rep.fail(w, "L82", "the block has `#k`/`##k`/`@k` slots, program alternatives or question surfaces, and no `bind:` line says which question position fills them (§8.4.3)")
        return
    defaults = [i for i, b in enumerate(binds) if b.predicate is None]
    if len(defaults) > 1 or (defaults and defaults[0] != len(binds) - 1):
        rep.fail(w, "L82", "at most one `bind:` line has no predicate, and it is the last (first match wins)")
    for b in binds:
        out_of_range = [a + 1 for a in b.variants if a >= n_alt]
        if out_of_range:
            rep.fail(w, "L82", f"`bind: {b.text}`: alt={'|'.join(map(str, out_of_range))} but the block has {n_alt} program template(s)")
            continue
        if b.surface >= n_surf:
            rep.fail(w, "L82", f"`bind: {b.text}`: surface={b.surface + 1} but the block has {n_surf} surface(s)")
            continue
        want = _bindable_slots(lane, b)
        got = {k for k in b.slots if not k.startswith("#q")}
        if want - got:
            rep.fail(w, "L82", f"`bind: {b.text}` leaves {sorted(want - got)} unbound")
        if got - want:
            rep.fail(w, "L82", f"`bind: {b.text}` binds {sorted(got - want)}, which nothing it selects uses")
        if tool == "python" and n_alt > 1 and "alt=" not in b.text:
            rep.fail(w, "L82", f"`bind: {b.text}`: the block has {n_alt} program templates; every line names its `alt=`")
        if tool == "lean" and any(k.startswith("&") for k in b.slots):
            rep.fail(w, "L82", f"`bind: {b.text}`: a structure slot `&k` fills a Python literal (§8.4.2, v2.6); a Lean block has none")
        if tool == "lean" and any(k.startswith("~") for k in b.slots):
            rep.fail(w, "L82", f"`bind: {b.text}`: a formula slot `~k` fills a Python expression (§8.4.2, v2.7); a Lean block has none")
        if tool == "lean" and n_surf > 1 and "surface=" not in b.text:
            rep.fail(w, "L82", f"`bind: {b.text}`: the block has {n_surf} question surfaces; every line names its `surface=`")


def lint_lane_proofs(lane: "LN.Lane", w: str, rep: Report) -> None:
    """v2.2 (P-B, L87): every outcome of the block has its record's tactic
    lines, one set per surface or one for all; the lines are indented and use
    no banned token."""
    proofs = lane.proofs()
    n_surf = LN.surfaces(lane)
    outcomes = list(lane.verdicts())
    if lane.list("signature"):
        outcomes.append(LN.CLAIM_OUTCOME if "claim" in lane.kinds() else LN.VALUE_OUTCOME)
    for oc in outcomes:
        by = proofs.get(oc)
        if not by:
            rep.fail(w, "L87", f"outcome {oc!r} has no `proof: {oc} =>` lines (the record's tactic lines, v2.2)")
            continue
        keys = set(by)
        if None in keys and len(keys) > 1:
            rep.fail(w, "L87", f"outcome {oc!r} has lines for all surfaces and for surface-numbered ones; write one or the other")
        elif None not in keys and keys != set(range(n_surf)):
            rep.fail(w, "L87", f"outcome {oc!r} has proof lines for surfaces {sorted(k + 1 for k in keys)}; the block has {n_surf}")
    for oc in proofs:
        if oc not in outcomes:
            rep.fail(w, "L87", f"`proof: {oc} =>` names no outcome of the block ({outcomes})")
    for oc, by in proofs.items():
        for surf, lines in by.items():
            for ln in lines:
                full = "  " + ln
                indent = len(full) - len(full.lstrip(" "))
                if indent % 2 or not ln.strip():
                    rep.fail(w, "L87", f"`proof: {oc}` line {ln!r}: indent by an even number of spaces, non-blank")
            _banned_in_tactics(["  " + ln for ln in lines], f"`proof: {oc}`", "L87", w, rep)


def index_lanes(all_lanes: list, rep: Report, fixture: bool = False) -> dict:
    """(stage, lane, tool) -> lane block. v2.4 (K2): a lane of a dual band
    (15, 16, 20, 23) may have one Lean and one Python block; anywhere else a
    second block of a lane fails L67, as does a second block of one tool."""
    by = {}
    for lane in all_lanes:
        lint_lane_block(lane, rep)
        if "expect-fail" in lane.header and not fixture:
            rep.fail(where(lane.path, lane.line), "L67", "`expect-fail:` belongs to the self-test fixture only")
        tool = lane.get("tool")
        for key in lane.keys:
            others = [t for t in ("lean", "python") if (*key, t) in by]
            if tool in others:
                rep.fail(where(lane.path, lane.line), "L67", f"second lane block for {key}")
                continue
            if others and not LN.dual_allowed(key[0]):
                rep.fail(where(lane.path, lane.line), "L67", f"second lane block for {key} (a {tool} block beside a {others[0]} block only in {LN.dual_scope()}, §6.1)")
                continue
            by[(*key, tool)] = lane
    return by


RAW_LANES = REPO / "docs/specs/03-tool-program-compiler/raw-lanes.tsv"


def read_raw_ledger(path: Path = RAW_LANES) -> dict:
    """raw-lanes.tsv (Spec 03 §3.7): (stage, lane) -> band of every raw-template Python lane key at the baseline."""
    out = {}
    header = None
    for line in path.read_text().split("\n"):
        if not line or line.startswith("#"):
            continue
        cells = line.split("\t")
        if header is None:
            header = cells
            if cells[:3] != ["band", "stage", "lane"]:
                raise ValueError(f"{path}: header {cells[:3]} is not band, stage, lane")
            continue
        out[(cells[1], cells[2])] = int(cells[0])
    return out


def raw_lane_findings(all_lanes: list, ledger: dict, full_run: bool) -> tuple:
    """L100 (Spec 03 §3.7): the raw-lane count per band may only go down.

    Keyed by (stage, lane), so a subset of files can never pass by counting
    fewer lanes: a raw Python lane key the ledger does not list is a new raw
    lane; an op lane the ledger still lists keeps a limit it no longer needs
    (remove the row in the same change, so the count cannot rise back); in a
    full run a ledger row with no Python lane block at all is stale. Returns
    ([(where, message)], {band: (raw lanes in the run, ledger rows of the band)})."""
    fails, now = [], {}
    seen_python = set()
    for lane in all_lanes:
        if lane.get("tool") != "python":
            continue
        for key in lane.keys:
            seen_python.add(key)
            band = int(key[0].split(".")[0])
            if lane.is_op_lane:
                if key in ledger:
                    fails.append((where(lane.path, lane.line), f"{key[0]} {key[1]} is an op lane, and raw-lanes.tsv still lists it: remove its row, so the band's raw-lane count cannot rise back"))
                continue
            now[band] = now.get(band, 0) + 1
            if key not in ledger:
                fails.append((where(lane.path, lane.line), f"{key[0]} {key[1]} is a new raw-template lane: the raw-lane count of band {band} may only go down (write it as an op lane, STYLE §8.5)"))
    if full_run:
        for key in sorted(set(ledger) - seen_python):
            fails.append((str(RAW_LANES.relative_to(REPO)), f"row {key[0]} {key[1]} names no Python lane block of any family file: remove it"))
    base: dict = {}
    for band in ledger.values():
        base[band] = base.get(band, 0) + 1
    return fails, {b: (n, base.get(b, 0)) for b, n in sorted(now.items())}


def _slot_numbers(match) -> set:
    out = set()
    for k, v in match.slots.items():
        if k.startswith("#"):
            out |= set(LN.lean_numbers(v))
    return out


def lint_record_lane(rec: Record, lanes: dict, rep: Report, missing: set, bank: dict) -> None:
    """L30-L32, L56 (static part), L59, L66 (record part): the record against
    its lane block."""
    w = where(rec.path, rec.line)
    key = (rec.header.get("stage"), rec.header.get("lane"))
    lane = lanes.get((*key, rec.header.get("tool")))
    other = [lanes[(*key, t)] for t in ("lean", "python") if (*key, t) in lanes]
    rec.lane = lane
    q = rec.qtext or rec.question
    qnums = LN.question_numbers(q)
    wording = lane.wording() if lane else set()
    tool, kind = rec.header.get("tool"), rec.header.get("kind")
    if lane is not None and lane.is_op_lane and tool == "python":
        try:  # §8.5: a number the op's emitter consumed (the `= 0` of `sympy.solve(lhs, x)`) counts as wording
            op_fill = next((c for c in OC.fill_variants(lane, q, rec.guess) if c.filled.body == rec.body), None)
        except OC.CompileError:
            op_fill = None  # lint_record_fill reports the compile failure (L83)
        if op_fill is not None:
            wording = wording | set(op_fill.consumed)
    sig = lean_signature(rec.body) if tool == "lean" else None
    # grounding (a1): every question number reaches the body (python) or the statement (lean)
    if tool == "python":
        try:
            have = set(LN.python_numbers(rec.body))
        except SyntaxError:
            have = set()
        rule, place = "L30", "the program"
    else:
        have = set(LN.statement_numbers(sig[1])) if sig else set()  # type-level numerals excluded (bug 8)
        rule, place = "L31", "the statement (every given is a hypothesis, §5.2)"
    for qn in qnums:
        if qn.merged in wording or qn.found_in(have):
            continue
        rep.fail(w, rule, f"question number {qn.text} does not appear in {place}")
    if lane is None:
        if other:
            rep.fail(w, "L67", f"record tool {tool} but the lane block says {other[0].get('tool')}")
        elif key not in missing:
            missing.add(key)
            rep.fail(w, "L67", f"lane {key[0]} {key[1]} has records but no ```lane block (STYLE §8.4)")
        return
    if tool == "lean" and kind not in lane.kinds():
        rep.fail(w, "L67", f"record kind {kind} but the lane block holds {lane.get('kind')}")
        return
    if tool == "python" and lane.is_op_lane:  # §8.5: no template to match (L32); L83 compares the record with the compiled program
        # the lane's declared letters (`declare: letters=w`, S3-CG) and the letters of the prose expressions its op
        # lines reference (`eN`, W-READ) are its lane-fixed names, as `emit` reads them (`compile.fixed_template`)
        for problem in LN.symbol_name_problems(rec.body, q, OC.record_fixed_template(lane, q, rec.body)):
            rep.fail(w, "L93", problem)
        return
    if tool == "lean" and lane.is_op_lane:  # Spec 03 T-403: no template to match (L32); L83 compares the record with the compiled statement
        return
    table = {fold_dashes(k).strip(): v for k, v in lane.verdicts().items()}
    if tool == "lean" and kind == "value" and fold_dashes(rec.guess).strip() in table:
        rep.fail(w, "L67", f"guess {rec.guess!r} is a verdict label of the lane's table: the record is kind verdict")
        return
    holes = rec.holes if kind == "value" else []
    if tool == "python":
        templates = LN.python_templates(lane.body)
        text = rec.body
    elif kind == "verdict":
        label = fold_dashes(rec.guess).strip()
        if label not in table:
            rep.fail(w, "L56", f"verdict guess {rec.guess!r} is not a label of the lane's verdict table {sorted(table)}")
            return
        templates = table[label]
        text = sig[1] if sig else ""
    else:
        # A value record of a pattern outcome (v2.2, §5.3) matches that
        # pattern's `verdict:` templates, not `signature:` (SIB-71, 2026-09-27).
        outcome = LN.outcome_of(lane, rec.guess) if tool == "lean" else LN.VALUE_OUTCOME
        templates = LN.outcome_templates(lane, outcome) if LN.is_pattern(outcome) else lane.list("signature")
        text = sig[1] if sig else ""
    match = None
    for index, tmpl in enumerate(templates):
        try:
            match = LN.match_template(tmpl, text, holes, qnums)
        except LN.TemplateError as exc:
            rep.fail(where(lane.path, lane.line), "L32", f"template {tmpl[:60]!r}: {exc}")
            continue
        if match:
            rec.surface = index
            break
    if not match:
        near = difflib.get_close_matches(text, templates, n=1, cutoff=0.0)
        hint = "\n".join(difflib.unified_diff((near[0] if near else "").split("\n"), text.split("\n"), "template", "record", lineterm="", n=0))
        rep.fail(w, "L32", f"the {'program' if tool == 'python' else 'signature'} matches no template of lane {key[1]} (one template per lane, §8.4):\n{hint}")
        return
    rec.match = match
    if tool == "python":  # v2.3 L93: every sympy symbol is a letter the question writes (or a lane-fixed name)
        for problem in LN.symbol_name_problems(rec.body, q, templates[rec.surface]):
            rep.fail(w, "L93", problem)
        # v2.6 L97: every `&k` holds a question structure, and every question structure reaches the program
        for problem in LN.structure_problems(rec.body, q, templates[rec.surface], match.slots):
            rep.fail(w, "L97", problem)
        # v2.7 L97: every `~k` holds a question formula, and every question formula reaches the program
        for problem in LN.formula_problems(rec.body, q, templates[rec.surface], match.slots):
            rep.fail(w, "L97", problem)
    if kind == "value" and tool == "lean":
        got = {span[0] for span in match.holes}
        for k in range(1, len(holes) + 1):
            if k not in got:
                rep.fail(w, "L32", f"hole ?{k} ({holes[k - 1]!r}) has no position in the lane template")
    readings = LN.question_number_set(q)
    for num in sorted(_slot_numbers(match) - readings):
        rep.fail(w, rule, f"literal {num} fills a question slot (#k) but the question has no {num}")
    # L59 (hints) is retired in v2.2: the lane's `proof:` lines fix every hint list, and L83 compares them byte for byte


def _hint_lists(body: str) -> list:
    out = []
    for m in re.finditer(r"\b(n?linarith|positivity|nlinarith!?)\s*\[", body):
        depth, i = 1, m.end()
        while i < len(body) and depth:
            depth += {"[": 1, "]": -1}.get(body[i], 0)
            i += 1
        out.append((m.group(1), body[m.end(): i - 1]))
    return out


def lint_record_fill(rec: Record, rep: Report, dual: bool = False) -> None:
    """v2.2 L83: the record is what its lane block emits. The block's `bind:`
    line for the record's question, its template, the holes derived from the
    guess, its `proof:` lines and the derived `open` line give a body, and the
    record's body is that body byte for byte (sampler and beside records).
    v2.4 (K1): with a variant list the record equals the fill of one of the
    line's variants. v2.4 (K2): a sampler record of a dual lane has the tool
    its draw key picks (admission never emits the other)."""
    lane = rec.lane
    if lane is None:
        return
    w = where(rec.path, rec.line)
    q = rec.qtext or rec.question
    h = rec.header
    key = LN.DrawKey(h.get("stage"), h.get("lane"), int(h.get("seed", 0)), dual) if str(h.get("seed", "")).isdigit() else None
    if dual and key is not None and h.get("source") == "sampler" and key.tool() != h.get("tool"):
        rep.fail(w, "L83", f"a dual lane (§6.1): the draw key picks {key.tool()} at seed {key.seed}, so admission never emits this {h.get('tool')} record")
        return
    try:
        fs = [c.filled for c in OC.fill_variants(lane, q, rec.guess)] if lane.is_op_lane else LN.fill_variants(lane, q, rec.guess)
    except LN.FillError as exc:
        rep.fail(w, "L83", f"the lane block cannot emit this record: {exc}")
        return
    except OC.CompileError as exc:
        rep.fail(w, "L83", f"the op lane cannot compile this record: {exc}")
        return
    f = next((x for x in fs if x.body == rec.body), None)
    if f is None:
        f = fs[key.variant(len(fs)) if key is not None and len(fs) > 1 else 0]
        diff = "\n".join(difflib.unified_diff(f.body.split("\n"), rec.body.split("\n"), "lane-block fill", "record", lineterm="", n=0))
        alts = f" (none of its {len(fs)} variants; the diff is against alt={f.alt + 1}, the one the draw key picks)" if len(fs) > 1 else ""
        rep.fail(w, "L83", f"the record is not its lane block's fill (bind line {f.bind_index + 1 if f.bind_index >= 0 else 'none'}){alts}:\n{diff}")
        return
    if rec.header.get("tool") == "lean":
        rec.surface = f.surface
        rec.match = f.match


def record_predicate_hits(rec: Record, answer: str) -> list[str]:
    """L66: the record's own instance must not be one its lane rejects."""
    lane = rec.lane
    if lane is None:
        return []
    hits = []
    for key, code in (("degenerate", "degenerate_instance"), ("exclude", "template_excluded")):
        for src in lane.list(key):
            try:
                if LN.compile_predicate(src)(rec.qtext, answer):
                    hits.append(f"the instance satisfies `{key}: {src}` (admission rejects it as {code})")
            except LN.PredicateError:
                pass
            except Exception as exc:  # a predicate that raises on a real draw is a broken predicate
                hits.append(f"`{key}: {src}` raised {type(exc).__name__}: {exc}")
    return hits


needs_witness, witness_theorem, negation_pair = LN.needs_witness, LN.witness_theorem, LN.negation_pair
_binder_groups, _refutation, _closed = LN.binder_groups, LN.refutation, LN.closed


def uniqueness_job(rec: Record, controls: list) -> tuple[str, list, dict] | None:
    """Body + theorem u + one refutation per control (STYLE.md §5.4). Returns
    (text, theorem names, {control name: Control}) or None when the record
    has no valued outcome or no template match. `u` is `lane_spec`'s, the one
    the emitter checks too."""
    lane, match = rec.lane, rec.match
    if lane is None or match is None or rec.header.get("tool") != "lean" or not rec.outcome:
        return None
    if not lane.body.strip():
        return None  # the lane block's own L57 reports the missing proof once, not on every record
    si, sline = lean_signature(rec.body)
    u = LN.uniqueness_part(lane, rec.outcome, sline, match, rec.holes)
    if u is None:
        return None
    holes = rec.holes
    parts, names, cmap = [rec.body, u], ["t", "u", "ht"], {}
    neq = lane.get("neq") or "norm_num"
    for i, ctl in enumerate(controls, 1):
        wrong = [x.strip() for x in ctl.header.get("wrong", "").split(" ; ")]
        if len(wrong) != len(holes):
            continue
        stmt = LN.statement_at(sline, match, wrong)
        under = " ".join("_" for _ in holes)
        parts.append(f"theorem c{i} : ¬ ({stmt}) := fun h => absurd (u {under} h) (by {neq})")
        names.append(f"c{i}")
        cmap[f"c{i}"] = ctl
    return "\n".join(parts), names, cmap


def op_lane_theorem_job(rec: Record) -> tuple[str, list] | None:
    """Spec 03 T-405 L-3: the theorems beside a Lean op-lane record (`u`/`ht`,
    the refutations, `w`), built as admission builds them: `emit.emit` gives
    the record's body with the builder statements (`Emitted.lean_op`), and
    `emit.check_theorems` writes the set from them (`Statement.uniqueness`,
    `lean.exclusivity`, `Statement.witness`); an op lane has no slot map for
    `uniqueness_job`/`exclusivity_job` to read. Returns (text, theorem names)
    or None when nothing beside `t` needs checking. Raises `emit.EmitError`
    (no Lean op compiler before T-403, a body that is not the record's, a
    missing refutation or witness), which the caller reports under L56."""
    h = rec.header
    key = LN.DrawKey(h.get("stage"), h.get("lane"), int(h["seed"])) if str(h.get("seed", "")).isdigit() else None
    em = EM.emit(rec.lane, rec.qtext or rec.question, rec.guess, key)
    if em.body != rec.body:
        raise EM.EmitError("fill_error", "the op lane's Lean body is not the record's body (L83 reports the diff)")
    extra, names = EM.check_theorems(rec.lane, em)
    return ("\n".join([rec.body, extra]), list(names)) if extra else None


def exclusivity_job(rec: Record) -> tuple[str, list] | None:
    """STYLE.md §5.3: the record's outcome excludes every other outcome of its
    lane's table at this instance, and a statement with hypotheses is not
    vacuous (`lane_spec.exclusivity_part`, the builder admission uses too).
    Returns (text, theorem names) or None when nothing needs checking."""
    lane, match = rec.lane, rec.match
    if lane is None or match is None or rec.header.get("tool") != "lean" or not rec.outcome:
        return None
    sig = lean_signature(rec.body)
    if sig is None:
        return None
    parts, names = LN.exclusivity_part(lane, rec.outcome, rec.surface, sig[1], match, rec.holes if LN.has_holes(lane, rec.outcome) else [])
    if not parts:
        return None
    return "\n".join([rec.body] + parts), ["t"] + names


# ---------------------------------------------------------------- controls

NUMERIC_ONLY = re.compile(r"^[\d\s\-−/.+*()^√,;!\[\]{}∅¬∈∉]*$")


def lint_control_v1(ctl: Control, parent: Record | None, rep: Report, results: dict) -> None:
    w = where(ctl.path, ctl.line)
    if parent is None:
        rep.fail(w, "L60", f"control `of: {ctl.header.get('of')}` names no Lean record in this file")
        return
    if ctl.body == parent.body:
        rep.fail(w, "L61", "control body equals its parent body")
        return
    pl, cl = parent.body.split("\n"), ctl.body.split("\n")
    if len(pl) != len(cl):
        rep.fail(w, "L61", "control changes the number of lines")
        return
    sig = lean_signature(parent.body)
    kind = parent.header.get("kind")
    for i, (a, b) in enumerate(zip(pl, cl)):
        if a == b:
            continue
        allowed = (sig and i == sig[0] and kind in {"value", "polarity"}) or (kind == "claim" and a.strip().startswith("have "))
        if not allowed:
            rep.fail(w, "L61", f"control changes line {i + 1}, which is not the statement (value/polarity) or a `have` (claim)")
        sm = difflib.SequenceMatcher(None, a, b)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal" and not (NUMERIC_ONLY.match(a[i1:i2]) and NUMERIC_ONLY.match(b[j1:j2])):
                rep.fail(w, "L62", f"control edits non-literal text {a[i1:i2]!r} -> {b[j1:j2]!r}")
    res = results.get(("ctl", ctl.body))
    if res is None:
        rep.fail(w, "L63", "control was not run (Lean disabled)")
        return
    ran, why = lean_ran(res)
    if not ran:
        rep.fail(w, "L51", f"control not checked: {why}")
        return
    ok, why = lean_verdict(res)
    if ok:
        rep.fail(w, "L63", "Lean ACCEPTED the wrong value: the template does not pin it (R8)")
        return
    parsed = parse_lean_output(res["out"])
    errs = [m["text"] for m in parsed["msgs"] if m["sev"] == "error"]
    if not errs and res["rc"] == 0:
        # rejected only through sorry/axioms: a failed proof that reported no error
        pass
    for e in errs:
        if LEAN_SYNTAXISH.search(e):
            rep.fail(w, "L64", f"control fails for a syntax or name reason, not the value: {e.splitlines()[0][:160]}")
            break




def lint_control_v2(ctl: Control, parent: Record | None, rep: Report, results: dict) -> None:
    """STYLE.md §5.4 controls (REVIEW-1 B-3b, B-3c, m-3): an optional
    regression test of a value record. Its body is derived, its rejection must
    be real Lean output that is not an elaboration error of the wrong value,
    and it counts through the refutation built from `u` (checked with the
    parent's uniqueness job, L64)."""
    w = where(ctl.path, ctl.line)
    if parent is None:
        rep.fail(w, "L60", f"control `of: {ctl.header.get('of')}` names no Lean record in this file")
        return
    if parent.header.get("kind") != "value":
        rep.fail(w, "L60", f"controls belong to value records; {parent.key} is {parent.header.get('kind')} (a verdict or claim is pinned by its table or its own proof, m-3)")
        return
    holes = parent.holes
    wrong = [x.strip() for x in ctl.header.get("wrong", "").split(" ; ")]
    if len(wrong) != len(holes):
        rep.fail(w, "L62", f"`wrong:` has {len(wrong)} value(s) for {len(holes)} hole(s) (` ; `-separated, in hole order)")
        return
    if wrong == holes:
        rep.fail(w, "L62", "`wrong:` equals the true hole values")
        return
    if parent.match is None:
        rep.fail(w, "L61", "the parent matches no lane template, so its hole positions are unknown")
        return
    si, sline = lean_signature(parent.body)
    want = LN.body_with_holes(parent.body, si, sline, parent.match, wrong)
    if ctl.body != want:
        diff = "\n".join(difflib.unified_diff(want.split("\n"), ctl.body.split("\n"), "derived", "control", lineterm="", n=0))
        rep.fail(w, "L61", f"the control is not its parent with every hole position set to `wrong:` and nothing else:\n{diff}")
        return
    res = results.get(("ctl", ctl.body))
    if res is None:
        rep.fail(w, "L63", "control was not run (Lean disabled)")
        return
    ran, why = lean_ran(res)
    if not ran:
        rep.fail(w, "L51", f"control not checked: {why}")
        return
    ok, _ = lean_verdict(res)
    if ok:
        rep.fail(w, "L63", "Lean ACCEPTED the wrong value: the statement does not pin it")
        return
    line = first_error_line(res)
    if line == si + 1:
        errs = [m["text"].split("\n")[0] for m in parse_lean_output(res["out"])["msgs"] if m["sev"] == "error"]
        rep.fail(w, "L63", f"the wrong value does not elaborate (first error on the signature line: {errs[0][:120] if errs else ''}); a control must be a well-typed false statement")


# ---------------------------------------------------------------- coverage

def parse_coverage(block: Block, rep: Report) -> dict:
    lines = [l for l in block.text.split("\n") if l.strip()]
    spec = {"module": None, "stages": None, "rows": [], "line": block.line, "path": block.path}
    for off, line in enumerate(lines):
        if line.startswith("module:"):
            spec["module"] = line.split(":", 1)[1].strip()
            continue
        if line.startswith("stages:"):
            spec["stages"] = line.split(":", 1)[1].split()
            continue
        if line.startswith("stage |"):
            continue
        if line.startswith("expect-fail:"):
            spec["expect-fail"] = line.split(":", 1)[1].strip()
            continue
        cells = [c.strip() for c in line.split("|")]
        if len(cells) != 5:
            rep.fail(where(block.path, block.line), "L70", f"coverage row needs 5 cells: {line!r}")
            continue
        spec["rows"].append(dict(zip(["stage", "lane", "tool", "status", "note"], cells)))
    return spec


def lint_coverage(covs: list[dict], records: list[Record], controls: list[Control], sampler: Sampler, n_seeds: int, rep: Report, full_run: bool, lanes: dict | None = None, sec8: dict | None = None, notes: list | None = None, fills: dict | None = None) -> dict:
    stats = {"rows": 0, "record": 0, "beside": 0, "none": 0, "lean_lanes": 0}
    lanes = lanes or {}
    notes = notes if notes is not None else []
    seen: dict = {}
    seen_where: dict = {}
    by_module: dict = {}
    unit_parts: dict = {}  # (module, band) -> [(stages of the block in the unit, where)]
    for cov in covs:
        w = where(cov["path"], cov["line"])
        if cov["stages"]:
            key = ("stages", " ".join(cov["stages"]))
            by_module.setdefault(key, {"stages": cov["stages"], "rows": []})["rows"] += [(r, w) for r in cov["rows"]]
            stages = cov["stages"]
        elif cov["module"]:
            stages = sampler.module_stages(cov["module"])
            by_module.setdefault(("module", cov["module"]), {"stages": stages, "rows": []})["rows"] += [(r, w) for r in cov["rows"]]
        else:
            rep.fail(w, "L70", "coverage block declares neither `module:` nor `stages:`")
            continue
        per_unit: dict = {}
        for st in stages:
            u = sampler.stage_unit(st)
            if u:
                per_unit.setdefault(u, []).append(st)
        for u, sts in per_unit.items():
            unit_parts.setdefault(u, []).append((sts, w))
    for w, msg in unit_partition_findings(unit_parts, sampler, full_run, rep):
        rep.fail(w, "L77", msg)
    for key, group in by_module.items():
        live = set()
        for st in group["stages"]:
            try:
                live |= {(st, lane) for lane in sampler.lanes(st, n_seeds)}
            except Exception as exc:
                rep.fail(str(key), "L71", f"cannot draw lanes of {st}: {exc}")
        declared = {}  # (stage, lane, tool) -> (row, where); v2.4: a dual lane has one row per tool
        for r, w in group["rows"]:
            k = (r["stage"], r["lane"], r["tool"])
            others = [t for t in ("lean", "python") if (r["stage"], r["lane"], t) in declared]
            if k in declared or (others and not LN.dual_allowed(r["stage"])):
                rep.fail(w, "L72", f"(stage, lane) {k[:2]} listed twice" + ("" if k in declared else f" (a second tool only in {LN.dual_scope()}, §6.1)"))
                continue
            declared[k] = (r, w)
        declared_lanes = {k[:2]: declared[k] for k in declared}
        for k in sorted(live - set(declared_lanes), key=lambda x: (stage_key(x[0]), x[1])):
            rep.fail(str(key[1]), "L71", f"live lane {k} (seeds 1..{n_seeds}) has no coverage row")
        for k in sorted(set(declared_lanes) - live, key=lambda x: (stage_key(x[0]), x[1])):
            rep.fail(declared_lanes[k][1], "L71", f"coverage row {k} is not a live lane in seeds 1..{n_seeds}")
        for (st, lane, _tool), (r, w) in declared.items():
            seen[(st, lane, _tool)] = r
            seen_where[(st, lane, _tool)] = w
            stats["rows"] += 1
            status, tool = r["status"], r["tool"]
            if status not in {"record", "beside", "none"}:
                rep.fail(w, "L73", f"status {status!r} not in record|beside|none")
                continue
            stats[status] += 1
            if CFG.v2 and sec8 is not None:
                path = REPO / w.rsplit(":", 1)[0]
                for bad in unresolved_citations(r["note"], path, sec8):
                    rep.fail(w, "L78", f"coverage row {st} {lane}: {bad}")
            if CFG.v2 and status == "none" and lanes.get((st, lane, tool)) is not None:
                blk = lanes[(st, lane, tool)]
                rep.fail(where(blk.path, blk.line), "L67", f"lane block for {st} {lane}, whose coverage status is none")
            if status == "none":
                if not r["note"]:
                    rep.fail(w, "L74", f"no-variant row {st} {lane} gives no reason")
                continue
            if tool not in band_tool_rule(st):
                rep.fail(w, "L04", f"coverage tool {tool} not allowed in band of {st}")
            src = "sampler" if status == "record" else "beside"
            row_tools = {t for t in ("lean", "python") if (st, lane, t) in declared}
            recs_all = [x for x in records if x.header.get("stage") == st and x.header.get("lane") == lane and x.header.get("source") == src]
            recs = [x for x in recs_all if x.header.get("tool") == tool]
            if not recs:
                rep.fail(w, "L75", f"{st} {lane} status {status} but no {src} {tool} record exists")
            for x in recs_all:
                if x.header.get("tool") not in row_tools:
                    rep.fail(where(x.path, x.line), "L75", f"record tool {x.header.get('tool')} but coverage says {tool}")
            if tool == "lean" and recs:
                stats["lean_lanes"] += 1
                if not CFG.v2:
                    lint_lane_controls(st, lane, recs, controls, w, rep)
            if CFG.v2 and recs:
                big = max(x.header.get("_tokens", 0) for x in recs)
                if big > TOKEN_SOFT_CAP and "over 512:" not in r["note"]:
                    rep.fail(w, "L91", f"{st} {lane}: a record has {big} tokens; the row note must say `over 512: <why no shorter faithful form exists>` (§9)")
                opens = {x.body.split("\n")[1] if x.body.count("\n") and x.body.split("\n")[1].startswith("open") else "-" for x in recs if x.header.get("tool") == "lean"}
                if len(opens) > 1:
                    rep.fail(w, "L48", f"{st} {lane}: the `open` line differs between records {sorted(opens)}; it is a function of the lane (§5.1)")
    if CFG.v2:
        lint_draw_rules(seen, seen_where, lanes, sampler, n_seeds, rep, notes, fills, records)
    for x in records:
        k = (x.header.get("stage"), x.header.get("lane"))
        rows_k = [seen[(*k, t)] for t in ("lean", "python") if (*k, t) in seen]
        if not rows_k:
            rep.fail(where(x.path, x.line), "L76", f"record for {k} has no coverage row")
        elif seen.get((*k, x.header.get("tool")), rows_k[0])["status"] == "none":
            rep.fail(where(x.path, x.line), "L76", f"record for {k} but coverage says no variant")
    return stats


def unit_partition_findings(unit_parts: dict, sampler: "Sampler", full_run: bool, rep: Report, declared: dict | None = None) -> list:
    """L77 per (generator module, band) unit (REVIEW-2 M-8): the coverage
    blocks of the run that touch a unit partition its registered substages.
    `unit_parts` maps a unit to [(its stages in one block, where)]. Returns
    the failures; a unit the run cannot judge adds an incomplete note."""
    declared = unit_declarers(sampler) if declared is None and unit_parts else (declared or {})
    out = []
    for unit, parts in unit_parts.items():
        in_run = set()
        for _, w in parts:
            f = Path(w.rsplit(":", 1)[0])
            in_run.add((f if f.is_absolute() else REPO / f).resolve())
        declarers = declared.get(unit, set())
        complete = l77_complete(full_run, declarers, in_run)
        label = f"{unit[0].split('generators/')[-1]} band {unit[1]}"
        fails, incomplete = module_partition_findings(label, parts, sampler.unit_stages(unit) if complete else [], complete, declarers - in_run)
        out += fails
        rep.incomplete += incomplete
    return out


def unit_declarers(sampler: "Sampler") -> dict:
    """{(module, band): family files whose coverage blocks cover a stage of
    that unit}, over the whole traces tree. L77 judges a unit complete on a
    run that holds all of them (REVIEW-2 M-8: v2.1 keyed the partition on a
    `module:` field, so a file that declared only `stages:` escaped it)."""
    out: dict = {}
    for path in family_files():
        for b in fenced_blocks(path):
            if b.info != "coverage":
                continue
            lines = [l.strip() for l in b.text.split("\n")]
            st_line = next((l for l in lines if l.startswith("stages:")), None)
            mod_line = next((l for l in lines if l.startswith("module:")), None)
            stages = st_line.split(":", 1)[1].split() if st_line else (sampler.module_stages(mod_line.split(":", 1)[1].strip()) if mod_line else [])
            for st in stages:
                u = sampler.stage_unit(st)
                if u:
                    out.setdefault(u, set()).add(path.resolve())
    return out


def l77_complete(full_run: bool, declarers: set, in_run: set) -> bool:
    """A run can judge a split module's completeness when it is a no-argument
    run or holds every file that declares the module."""
    return full_run or (bool(declarers) and declarers <= in_run)


def module_partition_findings(module: str, parts: list, module_stages: list, complete: bool, absent: set) -> tuple[list, list]:
    """L77 (v2.1, bug 2): the `stages:` lists of a split module's coverage
    blocks partition its substages. Duplicates are checked in any run; missing
    substages when the run includes every file that declares the module
    (`complete`), which a no-argument run always does. v2 checked missing
    substages only on a no-argument run, so a file-scoped run of a split
    module could never PASS. Returns (failures [(where, msg)], incomplete notes)."""
    union = [st for stages, _ in parts for st in stages]
    fails, incomplete = [], []
    dup = sorted({st for st in union if union.count(st) > 1}, key=stage_key)
    if dup:
        fails.append((parts[0][1], f"module {module}: substages {dup} are claimed by two coverage blocks"))
    if complete:
        missing = sorted(set(module_stages) - set(union), key=stage_key)
        if missing:
            fails.append((parts[0][1], f"module {module}: substages {missing} are in no coverage block"))
    else:
        names = sorted(p.name for p in absent)
        incomplete.append(f"L77 module completeness for {module} needs every file that declares it in the run (missing: {names})")
    return fails, incomplete


@functools.lru_cache(maxsize=1)
def style_rulings() -> dict:
    """STYLE §0's ruling table: {id: row text} for rows whose first cell
    starts with an id `R<n>`, `P<n>` or `W<n>`."""
    out = {}
    text = STYLE.read_text()
    sec = text.split("## 0. Rulings", 1)[1].split("\n## ", 1)[0]
    for line in sec.split("\n"):
        m = re.match(r"\| ((?:\d{4}-\d{2}-\d{2} )?([RPW]\d+)\b.*?) \|", line)
        if m:
            out[m.group(2)] = line
    return out


def floor_ruling(note: str, stage: str) -> str | None:
    """The id of a maintainer ruling the note cites (`maintainer ruling <id>`) whose
    §0 row names L66 and the stage: the one licence for a predicate that
    rejects more than half of a lane's draws (REVIEW-2 M-14)."""
    rulings = style_rulings()
    for rid in re.findall(r"maintainer ruling ([RPW]\d+)", note):
        row = rulings.get(rid, "")
        if "L66" in row and re.search(rf"(?<![\d.]){re.escape(stage)}(?![\d])", row):
            return rid
    return None


def held_out_fires(pred, st: str, names: list, row_notes: str, n: int, sampler) -> tuple:
    """L66 evidence past the coverage seeds (bands 2-6 build, 2026-09-27). A
    predicate that fires on no draw of seeds 1..n is still evidence when the
    coverage note cites `held-out seed S` (S > n) and the draw of seed S is
    one of the block's lanes and the predicate fires on it: a rare generator
    path (a fallback, a truncation) that seeds 1..n miss is a real instance.
    Seed S is drawn from every generator of the stage (STYLE §6.5); the draws
    of the block's lanes among them are the evidence.
    Returns (seeds that fire, [(seed, why) for cited seeds that do not])."""
    fired, missed = [], []
    for seed in sorted({int(x) for x in re.findall(r"held-out seed (\d+)", row_notes)}):
        if seed <= n:
            missed.append((seed, f"it is inside the coverage seeds 1..{n}, where the predicate fires on no draw"))
            continue
        try:
            at = sampler.draws_at(st, seed)
        except Exception as exc:
            missed.append((seed, f"cannot draw it: {type(exc).__name__}: {exc}"))
            continue
        mine = [d for d in at if d["lane"] in names]
        if not mine:
            missed.append((seed, f"its lanes are {[d['lane'] for d in at]}, not one of {names}"))
        elif not any(d["question"] is not None and pred(d["question"], d["answer"]) for d in mine):
            missed.append((seed, "the predicate does not fire on it"))
        else:
            fired.append(seed)
    return fired, missed


def lint_block_draws(st: str, lane, rows: dict, sampler: Sampler, n: int, rep: Report, notes: list, admitted: dict) -> None:
    """L66 and L56 over the draws (seeds 1..n) of the lanes a lane block covers
    in substage `st`. `rows` maps each of those lanes to its (coverage row,
    where). Marks each draw a predicate rejects in `admitted[(st, lane,
    seed)]`: two generators of a stage draw at the same seed (STYLE §6.5), so
    the lane is part of a draw's key."""
    names = [l for l in lane.lanes if l in rows]
    label = " ".join(names)
    lw = where(lane.path, lane.line)
    try:
        draws = [d for d in sampler.draws(st, n) if d["lane"] in names]
    except Exception as exc:
        rep.fail(lw, "L66", f"cannot draw {st}: {exc}")
        return
    usable = [d for d in draws if d["question"] is not None]
    row_notes = " ".join(rows[l][0]["note"] for l in names)
    for key, code in (("degenerate", "degenerate_instance"), ("exclude", "template_excluded")):
        for src in lane.list(key):
            try:
                pred = LN.compile_predicate(src)
            except LN.PredicateError:
                continue
            try:
                hit_keys = [(d["lane"], d["seed"]) for d in usable if pred(d["question"], d["answer"])]
            except Exception as exc:
                rep.fail(lw, "L66", f"`{key}: {src}` raised on a draw of {st}: {type(exc).__name__}: {exc}")
                continue
            hits = len(hit_keys)
            for ln_hit, seed in hit_keys:
                admitted[(st, ln_hit, seed)] = False
            notes.append(f"{st} {label} {code} `{src}`: {hits}/{len(usable)} draws rejected")
            # The emptiness and half-floor tests are per lane (§6.4 "a lane's
            # draws"): a block that pools lanes must not let a clean lane dilute
            # a lane the predicate empties or mostly drops.
            hit_set = set(hit_keys)
            for ln in names:
                if rows[ln][0]["status"] != "record":
                    continue  # a beside lane admits nothing: its share dropped decides nothing (§6.3)
                own = [d for d in usable if d["lane"] == ln]
                h = sum((d["lane"], d["seed"]) in hit_set for d in own)
                if not own or not h:
                    continue
                if h == len(own):
                    rep.fail(lw, "L66", f"`{key}: {src}` rejects every draw of {st} {ln}: the lane is empty (status none or beside, §6.2)")
                elif h * 2 > len(own):
                    note = rows[ln][0]["note"]
                    if f"{h}/{len(own)}" not in note or floor_ruling(note, st) is None:
                        rep.fail(lw, "L66", f"`{key}: {src}` rejects {h}/{len(own)} draws of {st} {ln}, more than half: the coverage note of {ln} states the count `{h}/{len(own)}` and cites a maintainer ruling of STYLE §0 that names L66 and {st} (§6.4, REVIEW-2 M-14)")
            if hits == 0:
                fired, missed = held_out_fires(pred, st, names, row_notes, n, sampler)
                for seed, why in missed:
                    rep.fail(lw, "L66", f"`{key}: {src}` cites held-out seed {seed} of {st}: {why}")
                if not fired and not missed:
                    rep.fail(lw, "L66", f"`{key}: {src}` rejects no draw of {st} {label} in seeds 1..{n}: a predicate that never fires is not evidence (write it against a real instance, or cite `held-out seed S` in the coverage note for a seed S > {n} where it fires, §6.4)")
    if "verdict" in lane.kinds():
        table = verdict_labels(lane)
        record_lanes = {l for l in names if rows[l][0]["status"] == "record"}
        labels: dict = {}
        for d in usable:
            if d["lane"] not in record_lanes or not admitted.get((st, d["lane"], d["seed"]), True):
                continue
            lab = fold_dashes(to_render_minus(d["answer"])).strip()
            labels[lab] = labels.get(lab, 0) + 1
        if "value" not in lane.kinds():
            total = sum(labels.values())
            for lab in sorted(set(labels) - table):
                rep.fail(lw, "L56", f"{st} {label} draws the verdict {lab!r} ({labels[lab]}/{total}) and the verdict table has no statement for it")


def verdict_labels(lane: "LN.Lane") -> set:
    """The verdict labels a Lean block can state, dashes folded: a template block's `verdict:` table, or a Lean op
    lane's `type: <label> => label` declarations (an op lane has no table; W-LA, T-607)."""
    labels = lane.label_outcomes() if lane.is_op_lane else lane.verdicts()
    return {fold_dashes(k).strip() for k in labels}


def group_findings(draws: list, status: dict, block_of: dict, admitted: dict) -> list:
    """L53 (v2.1, item a) over one substage's draws. A template group is a set
    of lanes that share a question template (`LN.template_groups`); the
    question cannot tell its lanes apart, so the group, not the lane, is the
    unit of an answer's determinism. For each group with `record` lanes:

    * every record lane of the group is in one lane block, whose outcome table
      then covers the group and whose exclusivity checks run across it;
    * the group's admitted answers are not all one value (a constant answer is
      a copy, §6.2).

    `draws`: dicts with lane, template, answer, seed, question. `status`: lane
    -> coverage status. `block_of`: lane -> lane block (or None). `admitted`:
    (lane, seed) -> False for a draw a predicate rejects. Returns [(lanes, message)]."""
    out = []
    draws = [d for d in draws if status.get(d["lane"]) == "record"]  # a chain through a none lane joins nothing the tool channel sees
    for group in LN.template_groups(draws):
        rec = sorted(group)
        blocks = {id(block_of[l]): block_of[l] for l in rec if block_of.get(l) is not None}
        if len(blocks) > 1:
            shared = len({d["template"] for d in draws if d["lane"] in rec})
            out.append((rec, f"lanes {rec} share question templates ({shared} template keys) but sit in {len(blocks)} lane blocks: one block covers a template group (`lane: {' '.join(rec)}`), so its table and exclusivity checks span the group (§8.4, L53)"))
        answers = {fold_dashes(to_render_minus(d["answer"])).strip() for d in draws
                   if d["lane"] in rec and d["question"] is not None and admitted.get((d["lane"], d["seed"]), True)}
        if len(answers) == 1:
            out.append((rec, f"template group {rec} answers {next(iter(answers))!r} on every admitted draw: a constant answer is a copy (§6.2, L53)"))
    return out


def lint_draw_rules(seen: dict, seen_where: dict, lanes: dict, sampler: Sampler, n: int, rep: Report, notes: list, fills: dict | None = None, records: list | None = None) -> None:
    """The rules that read a substage's draws: per lane block (L66
    predicates, L56 table coverage, v2.2 L84 fills) and per template group
    (L53). `fills` collects the Python programs (L85) and Lean probes (L86)
    that `fill_phase` runs afterwards."""
    stages = sorted({k[0] for k in seen}, key=stage_key)
    for st in stages:
        tools = sorted({t for s_, _, t in seen if s_ == st})
        try:
            draws = sampler.draws(st, n)
        except Exception:
            draws = None  # reported by L71; the per-block rules below report their own draw failure
        record_tools: dict = {}  # lane -> tools with a `record` row (v2.4: the §6.1 group rule per tool)
        for tool in tools:  # v2.4 (K2): the rules run per tool; a dual lane's blocks are each checked on every draw
            rows = {lane: (seen[(st, lane, t)], seen_where[(st, lane, t)]) for s_, lane, t in seen if s_ == st and t == tool}
            admitted: dict = {}
            done = set()
            for lane_name, (row, w) in sorted(rows.items()):
                if row["status"] == "record":
                    record_tools.setdefault(lane_name, set()).add(tool)
                blk = lanes.get((st, lane_name, tool))
                if blk is None or row["status"] == "none" or id(blk) in done:
                    continue
                done.add(id(blk))
                lint_block_draws(st, blk, {l: rows[l] for l in blk.lanes if l in rows and rows[l][0]["status"] != "none"}, sampler, n, rep, notes, admitted)
                if fills is not None:
                    lint_block_fills(st, blk, {l for l in blk.lanes if l in rows and rows[l][0]["status"] == "record"}, sampler, n, rep, admitted, fills, records or [],
                                     dual={l for l in blk.lanes if is_dual(lanes, st, l)})
            if draws is None:
                continue
            status = {lane: row["status"] for lane, (row, _) in rows.items()}
            block_of = {lane: lanes.get((st, lane, tool)) for lane in rows}
            adm = {(ln, seed): ok for (s_, ln, seed), ok in admitted.items() if s_ == st}
            for group, msg in group_findings(draws, status, block_of, adm):
                blk = next((block_of[l] for l in group if block_of.get(l) is not None), None)
                rep.fail(where(blk.path, blk.line) if blk else rows[group[0]][1], "L53", f"{st}: {msg}")
        if draws is not None and len(tools) > 1:
            for group, msg in tool_set_findings(draws, record_tools):
                ws = [seen_where[(st, l, t)] for l in group for t in tools if (st, l, t) in seen_where]
                rep.fail(ws[0], "L53", f"{st}: {msg}")


def tool_set_findings(draws: list, record_tools: dict) -> list:
    """v2.4 (K2, §6.1 per tool): the `record` lanes of one template group have
    one tool set. T-012 (STYLE §2.1): a dual lane's question names its tool on an
    identifier line and a single-tool lane's does not, so a lane that is dual
    while a group-mate is Lean only would let the identifier name the lane:
    every question of the group with `Use Python.` (or with any identifier)
    would be that lane's, and inside a template group the lane is often the
    verdict. Returns [(lanes, message)]."""
    out = []
    rec = [d for d in draws if d["lane"] in record_tools]
    for group in LN.template_groups(rec):
        sets = {l: tuple(sorted(record_tools[l])) for l in sorted(group)}
        if len(set(sets.values())) > 1:
            out.append((sorted(group), f"lanes {sorted(group)} share question templates but have different tool sets {sets}: a template group has one tool set, or the tool identifier of the dual lanes names the lane (§6.1, T-012, L53)"))
    return out


@functools.lru_cache(maxsize=1)
def _bank() -> dict:
    return parse_phrases()


def _note_largest(largest: dict, key: tuple, count, q: str, seed: int, lane: str, tool: str, body: str, guess: str, dual: bool) -> None:
    """Keep, per lane block, the largest token count its admitted draws fill
    and every draw that reaches it: [tokens, {(seed, lane)}] (a draw is keyed
    by lane and seed, STYLE §6.5). The record text is the one make_record
    renders (question with a dual lane's tool identifier, body, guess, EOS)."""
    if count is None:
        return
    raw = f"{expected_question(q, seed, tool, _bank(), dual=dual)}\n<|tool|>{tool}\n{body}\n<|/tool|>\n<|A|>{guess}<|/A|>{EOS}"
    c, cur = count(raw), largest.get(key)
    if cur is None or c > cur[0]:
        largest[key] = [c, {(seed, lane)}]
    elif c == cur[0]:
        cur[1].add((seed, lane))


LARGEST_RX = re.compile(r"Largest admitted record of seeds (\d+)-(\d+): seed (\d+), (\d+) tokens")


def lint_largest_lines(paths: list, largest: dict, n: int, rep: Report, rewrite: bool, records: list) -> int:
    """L92 (v2.2, orchestrator 2026-09-27): a prose line `Largest admitted
    record of seeds 1-n: seed S, K tokens` states the largest record the next
    lane block fills over its admitted draws (seeds 1..n), recomputed here:
    K is the largest count and S one seed that reaches it. A stale line is a number that looks measured and
    is not (W-OPT: 35 lines went stale when proofs changed). With `rewrite`
    the line's seed and tokens are replaced by the recomputed values (tool
    output, never a hand edit); the historical figures in its parentheses
    stay. Returns the number of lines rewritten.

    The largest record is in the file (m-2, orchestrator 2026-09-27): S has a
    sampler record in the lane block. A line that names the right size while
    no record of it exists states a size nobody can read. Among tied seeds
    the rewrite picks the smallest recorded one, else the smallest. A record
    counts for a tied draw only when its lane is the draw's lane: two
    generators of a stage draw at the same seed (STYLE §6.5)."""
    fixed = 0
    for path in paths:
        path = Path(path).resolve()
        lines = path.read_text().split("\n")
        fences = [i + 1 for i, ln in enumerate(lines) if ln.startswith("```lane")]
        changed = False
        for i, ln in enumerate(lines):
            for m in LARGEST_RX.finditer(ln):
                w = where(path, i + 1)
                nxt = next((f for f in fences if f > i + 1), None)
                if (int(m.group(1)), int(m.group(2))) != (1, n):
                    rep.fail(w, "L92", f"`{m.group(0)}` names seeds {m.group(1)}-{m.group(2)}; the lint measures seeds 1-{n}")
                    continue
                got = largest.get((path, nxt)) if nxt else None
                if got is None:
                    rep.fail(w, "L92", f"`{m.group(0)}`: the next lane block (line {nxt}) fills no admitted draw of a record lane, so the line states nothing measured")
                    continue
                tok, ties = got[0], sorted(got[1])  # (seed, lane), smallest seed first
                have = {(str(r.header.get("seed")), r.header.get("lane")) for r in records
                        if r.lane is not None and Path(r.lane.path).resolve() == path and r.lane.line == nxt and r.header.get("source") == "sampler"}
                recorded = [(s, ln_) for s, ln_ in ties if (str(s), ln_) in have]
                seed = recorded[0][0] if recorded else ties[0][0]
                tie_seeds = sorted({s for s, _ in ties})
                if not recorded:
                    rep.fail(w, "L92", f"the lane block (line {nxt}) holds no sampler record of its largest admitted record ({tok} tokens, seeds {tie_seeds[:6]}): render one with make_record (§9 m-2)")
                named = int(m.group(3))
                if int(m.group(4)) == tok and named in tie_seeds and (any(s == named for s, _ in recorded) or not recorded):
                    continue
                if rewrite:
                    new = f"Largest admitted record of seeds 1-{n}: seed {seed}, {tok} tokens"
                    ln = ln.replace(m.group(0), new, 1)
                    lines[i] = ln
                    changed = True
                    fixed += 1
                else:
                    rep.fail(w, "L92", f"`{m.group(0)}` is stale: the lane block's largest admitted record is seed {seed}, {tok} tokens (`lint_records.py --rewrite-largest FILE` regenerates it)")
        if changed:
            path.write_text("\n".join(lines))
    return fixed


def lint_block_fills(st: str, lane, record_lanes: set, sampler: Sampler, n: int, rep: Report, admitted: dict, fills: dict, records: list, dual: set | None = None) -> None:
    """v2.2 L84: every admitted draw (seeds 1..n) of the block's `record` lanes
    selects a `bind:` line, and the fill is complete, canonical (Python) and
    grounded (L30/L31). Collects each Python program for L85 and, for Lean, one
    probe per (outcome, bind line, question template) on a draw that is not an
    exemplar's question, for L86: the kernel check of emitted records on draws
    nobody wrote. v2.4 (K1): every program variant of the selected bind line
    is filled, checked (L84, L93, L94) and run (L85) on every admitted draw;
    the L92 largest record is the variant the draw key picks. v2.4 (K2): a
    block of a dual lane (`dual`: the block's lanes that have a Lean and a
    Python block) is checked on every admitted draw, and counts for L92 only
    on the draws whose key picks its tool."""
    dual = dual or set()
    lw = where(lane.path, lane.line)
    try:
        draws = [d for d in sampler.draws(st, n) if d["lane"] in record_lanes and d["question"] is not None
                 and admitted.get((st, d["lane"], d["seed"]), True)]
    except Exception as exc:  # a stage that does not draw is also an L71 finding; L84 cannot run without draws
        rep.fail(lw, "L84", f"{st}: cannot draw the coverage seeds: {type(exc).__name__}: {exc}")
        return
    tool = lane.get("tool")
    wording = lane.wording()
    bad: dict = {}
    count = getattr(sampler, "count", None)
    largest = fills.setdefault("largest", {})
    lkey = (Path(lane.path).resolve(), lane.line)
    # v2.2 (W-NT finding): every (outcome, bind line, question template) gets
    # one probe on a draw whose question no exemplar has, even when an
    # exemplar covers the key. v2.2's first L86 skipped covered keys, so a
    # proof constant copied from the one exemplar (23.8 `(t - 108)`, 16.14
    # `10 * y < x`) passed: the only instance Lean saw was the exemplar's.
    exemplar_qs = set()
    for r in records:
        if r.lane is lane and r.header.get("tool") == "lean":
            exemplar_qs.add(r.qtext or r.question)
    covered = set()
    bad99: dict = {}  # Spec 03 op lanes: a draw the op line cannot compile (unresolved reference, unknown op, type mismatch, ...)
    for d in draws:
        q, guess = d["question"], to_render_minus(d["answer"])
        key = LN.DrawKey(st, d["lane"], d["seed"], d["lane"] in dual)
        picked = not key.dual or key.tool() == tool
        op_facts: dict = {}  # id(Filled) -> (consumed numbers, typing) of an op lane's variant
        try:
            if lane.is_op_lane:
                compiled = OC.fill_variants(lane, q, guess)
                fs = [c.filled for c in compiled]
                op_facts = {id(c.filled): (c.consumed, c.typing) for c in compiled}
            else:
                fs = LN.fill_variants(lane, q, guess)
        except LN.FillError as exc:
            bad.setdefault(f"fill fails ({exc.code}): {exc.detail[:140]}", []).append(d["seed"])
            continue
        except OC.CompileError as exc:
            (bad99 if exc.code in OP_LANE_CODES else bad).setdefault(f"op line does not compile ({exc.code}): {exc.detail[:140]}", []).append(d["seed"])
            continue
        if tool == "python":
            emitted = fs[key.variant(len(fs))] if len(fs) > 1 else fs[0]
            for f in fs:
                tag = f" (alt={f.alt + 1})" if len(fs) > 1 else ""
                if canonical_python(f.body) != f.body:
                    bad.setdefault(f"the filled program{tag} is not canonical (§4.1)", []).append(d["seed"])
                    continue
                try:
                    have = set(LN.python_numbers(f.body))
                except SyntaxError:
                    bad.setdefault(f"the filled program{tag} does not parse", []).append(d["seed"])
                    continue
                consumed = op_facts[id(f)][0] if op_facts else frozenset()
                miss = [x.text for x in LN.question_numbers(q) if x.merged not in wording and x.merged not in consumed and not x.found_in(have)]
                if miss:
                    bad.setdefault(f"a question number does not reach the filled program{tag} (L30)", []).append(d["seed"])
                    continue
                names = LN.symbol_name_problems(f.body, q, f.template)
                if names:
                    bad.setdefault(f"a sympy symbol of the filled program{tag} is not a question letter (L93): {names[0][:120]}", []).append(d["seed"])
                    continue
                structs = LN.structure_problems(f.body, q, f.template)
                if structs:
                    bad.setdefault(f"a structure of the filled program{tag} is not grounded (L97): {structs[0][:120]}", []).append(d["seed"])
                    continue
                forms = LN.formula_problems(f.body, q, f.template)
                if forms:
                    bad.setdefault(f"a formula of the filled program{tag} is not grounded (L97): {forms[0][:120]}", []).append(d["seed"])
                    continue
                api = API.l94_problems(f.body)
                if api:
                    bad.setdefault(f"the filled program{tag} uses a name the API manifest does not keep (L94): {api[0][:120]}", []).append(d["seed"])
                    continue
                typ, read = op_facts[id(f)][1] if op_facts else LN.outcome_typing(lane, LN.outcome_of(lane, guess), guess)
                fills.setdefault("python", []).append((lane, st, d["seed"], f.body, guess, typ, read, d["lane"], f.alt + 1 if len(fs) > 1 else 0))
                if f is emitted and picked and d["seed"] not in lane.form_rejects()[1].get(d["lane"], set()):
                    _note_largest(largest, lkey, count, q, d["seed"], d["lane"], tool, f.body, guess, key.dual)  # v2.5: a form-reject draw is never emitted
        else:
            f = fs[0]
            have = set(LN.statement_numbers(f.signature))
            miss = [x.text for x in LN.question_numbers(q) if x.merged not in wording and not x.found_in(have)]
            if miss:
                bad.setdefault(f"a question number does not reach the filled statement (L31): {miss}", []).append(d["seed"])
                continue
            if picked:
                _note_largest(largest, lkey, count, q, d["seed"], d["lane"], tool, f.body, guess, key.dual)
            pkey = (f.outcome, f.bind_index, d["template"])
            if pkey in covered or q in exemplar_qs:
                continue
            covered.add(pkey)
            fills.setdefault("lean", []).append((lane, st, d["seed"], f, guess, q))
    for msg, seeds in sorted(bad.items()):
        rep.fail(lw, "L84", f"{st} {' '.join(sorted(record_lanes))}: {len(seeds)}/{len(draws)} admitted draws: {msg} (seeds {seeds[:6]})")
    for msg, seeds in sorted(bad99.items()):
        rep.fail(lw, "L99", f"{st} {' '.join(sorted(record_lanes))}: {len(seeds)}/{len(draws)} admitted draws: {msg} (seeds {seeds[:6]})")


# CompileError codes that are the op line's own fault (L99); the others are fill failures (L84)
OP_LANE_CODES = frozenset({"unresolved_reference", "unreadable_span", "unknown_op", "op_arity", "op_arg_type",
                           "no_emitter", "printer_error", "emitter_prints", "emitter_statement", "not_op_lane"})


def _probe_record(lane, st: str, seed: int, f, guess: str, q: str) -> Record:
    """A Record for an emitted (not written) body, so the u / exclusivity
    builders of the exemplars serve the L86 probes unchanged."""
    kind = LN.outcome_kind(f.outcome)
    rec = Record(Path("probe"), 0, {"stage": st, "seed": str(seed), "kind": kind, "tool": "lean"}, "", question=q, tool="lean",
                 body=f.body, guess=guess, key=f"{st}/{seed}/probe", qtext=q)
    rec.lane, rec.match, rec.surface, rec.holes, rec.outcome = lane, f.match, f.surface, f.holes, f.outcome
    return rec


def fill_phase(fills: dict, args, rep: Report) -> dict:
    """L85: every admitted draw's filled program prints the DSL answer (the
    src executor: warm zygotes, fork per program, no network). L86: every
    Lean probe (one per outcome, bind line and question template no exemplar
    covers) kernel-checks with its `u` and exclusivity theorems, batched on
    the 3070. A run that did not run fails L51 and is never cached."""
    stats = {"python_draws": 0, "python_programs": 0, "lean_probes": 0}
    py = fills.get("python", [])
    if py:
        from olympiad_data.tool_records.pyexec import PyExecutor

        bodies = sorted({x[3] for x in py})
        stats["python_draws"], stats["python_programs"] = len(py), len(bodies)
        with PyExecutor(2) as ex:
            results = dict(zip(bodies, ex.run_many(bodies)))
        with PyExecutor(2, hashseed=L98_HASHSEED) as ex2:  # L98, after the first pool closes: at most 2 workers
            results2 = dict(zip(bodies, ex2.run_many(bodies)))
        bad98: dict = {}  # (id(block), stage, alt, problem kind) -> (block, [(seed, problem)])
        for lane, st, seed, body, guess, typ, read, dlane, alt in py:
            res, res2 = results[body], results2[body]
            if not res.ok:
                continue  # L85 names a body that does not run
            for problem in l98_problems(res.out, res2.rc, res2.out):
                kind = problem.split(" ", 1)[0] if problem.startswith(("exits", "stdout")) else ("unreadable" if " cannot be judged for order: " in problem else "unsorted")
                problem = f"alt={alt} " + problem if alt else problem
                bad98.setdefault((id(lane), st, alt, kind), (lane, []))[1].append((seed, problem))
        for (_, st, _, _), (lane, items) in bad98.items():
            rep.fail(where(lane.path, lane.line), "L98", f"{st}: {len(items)} filled draw program(s): {items[0][1][:200]} (seeds {[x[0] for x in items[:6]]})")
        bad: dict = {}
        formed: dict = {}  # v2.5 L96: (id(block), stage) -> (block, {lane: {seed}}) of form-only mismatches
        for lane, st, seed, body, guess, typ, read, dlane, alt in py:
            res = results[body]
            why = None
            if not res.ok:
                why = f"exit {res.rc}: {res.exc or res.err[:120]}"
            else:
                try:
                    g_, o_ = read_guess(guess, typ, read), read_stdout(res.out, typ)
                    if not same(g_, o_, typ):
                        why = "prints a value that is not the DSL answer"
                    elif not same_form(g_, o_, typ):
                        formed.setdefault((id(lane), st), (lane, {}))[1].setdefault(dlane, set()).add(seed)
                        if seed not in lane.form_rejects()[1].get(dlane, set()):
                            why = f"prints the DSL answer in another form (L95): {res.out.strip()[:80]!r}"
                except ValueError_ as exc:
                    why = f"unreadable: {exc}"
            if why:
                why = f"alt={alt} " + why if alt else why  # v2.4: every variant runs; name the one that failed
                bad.setdefault((id(lane), st, why.split(":")[0]), (lane, []))[1].append((seed, why))
        for (_, st, _), (lane, items) in bad.items():
            rep.fail(where(lane.path, lane.line), "L85", f"{st}: {len(items)} filled draw program(s) fail: {items[0][1][:160]} (seeds {[x[0] for x in items[:6]]})")
        l96_form_rejects(py, formed, rep)
    probes = fills.get("lean", [])
    stats["lean_probes"] = len(probes)
    if probes and args.no_lean:
        rep.incomplete.append(f"L86 not run: {len(probes)} Lean probes (--no-lean)")
    elif probes:
        run_probes(probes, args, rep)
    return stats


def l96_form_rejects(py: list, formed: dict, rep: Report) -> None:
    """v2.5 L96: a block's `form-reject:` seeds are exactly the coverage draws
    whose program prints the DSL answer in another form, per lane, and name a
    filed repair-queue entry. A stale or partial list fails, so a program
    change that moves one draw is seen."""
    queue = (REPO / ".agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md").read_text()
    blocks = {(id(x[0]), x[1]): x[0] for x in py}
    for (bid, st), lane in blocks.items():
        qid, declared = lane.form_rejects()
        seen = formed.get((bid, st), (lane, {}))[1]
        w = where(lane.path, lane.line)
        if qid is None:
            continue  # L95 via L85 fails every undeclared form mismatch
        if not re.search(rf"^### {re.escape(qid)} ", queue, re.M):
            rep.fail(w, "L96", f"{st}: form-reject names {qid}, which is not an entry of the repair queue")
        for ln in sorted(set(declared) | set(seen)):
            extra, missing = sorted(declared.get(ln, set()) - seen.get(ln, set())), sorted(seen.get(ln, set()) - declared.get(ln, set()))
            if extra:
                rep.fail(w, "L96", f"{st} {ln}: form-reject lists seeds {extra} whose program prints the DSL answer's form (or that no admitted draw has)")
            if missing:
                rep.fail(w, "L96", f"{st} {ln}: form mismatches at seeds {missing} are not in form-reject")


def run_probes(probes: list, args, rep: Report) -> None:
    from olympiad_data.tool_records import lean_batch as LB

    items, owners = [], []
    for lane, st, seed, f, guess, q in probes:
        rec = _probe_record(lane, st, seed, f, guess, q)
        extra, names = [], ["t"]
        if lane.is_op_lane:  # S3-LQ: an op lane's probe gets the op's theorems, as its records do (T-405 L-3)
            try:
                v = op_lane_theorem_job(rec)
            except EM.EmitError as exc:
                rep.fail(where(lane.path, lane.line), "L86", f"{st} seed {seed} ({f.outcome}): cannot build the probe's op-lane theorems: {exc}")
                continue
            if v:
                extra.append(v[0][len(rec.body) + 1:])
                names += v[1][1:]
            items.append(LB.Item(rec.body, "\n".join(extra), tuple(names)))
            owners.append((lane, st, seed, f))
            continue
        try:
            u = uniqueness_job(rec, [])
            if u:
                extra.append(u[0][len(rec.body) + 1:])
                names += u[1][1:]
            v = exclusivity_job(rec)
            if v:
                extra.append(v[0][len(rec.body) + 1:])
                names += v[1][1:]
        except LN.TemplateError as exc:
            rep.fail(where(lane.path, lane.line), "L86", f"{st} seed {seed} ({f.outcome}): cannot build the probe's u/exclusivity theorems: {exc}")
            continue
        items.append(LB.Item(rec.body, "\n".join(extra), tuple(names)))
        owners.append((lane, st, seed, f))
    try:
        env = LB.remote_environment()
    except LB.LeanNotRun as exc:
        for lane, st, seed, f in owners:
            rep.fail(where(lane.path, lane.line), "L51", f"{st} seed {seed}: L86 probe not run: {exc}")
        return
    cache = Cache(None if args.no_cache else DEFAULT_CACHE, None)
    cache.add_kind("probe", hashlib.sha256((env + "probe-v1").encode()).hexdigest()[:16])
    verdicts: dict = {}
    todo = []
    for i, it in enumerate(items):
        key = it.body + "\0" + it.extra + "\0" + ",".join(it.names)
        hit = cache.get("probe", key)
        if hit is not None:
            verdicts[i] = hit
        else:
            todo.append((i, key))
    print(f"lean probes: {len(items)} items, {len(todo)} to run, {len(items) - len(todo)} cached, {cache.forged} cache entries failed the MAC", file=sys.stderr)
    batch = 30
    chunks = [todo[k:k + batch] for k in range(0, len(todo), batch)]

    def one(chunk):
        return chunk, LB.run_batch([items[i] for i, _ in chunk])

    with cf.ThreadPoolExecutor(max_workers=max(1, min(args.jobs, 2))) as pool:
        futs = [pool.submit(one, c) for c in chunks]
        for n_done, fut in enumerate(cf.as_completed(futs), 1):
            try:
                chunk, res = fut.result()
            except LB.LeanNotRun as exc:
                rep.fail("lean-probes", "L51", f"a probe batch did not run: {exc}")
                continue
            for (i, key), v in zip(chunk, res.verdicts):
                verdicts[i] = cache.put("probe", key, {"ok": v.ok, "reason": v.reason, "theorem": v.theorem})
            print(f"lean probes: batch {n_done}/{len(chunks)}", file=sys.stderr)
    for i, (lane, st, seed, f) in enumerate(owners):
        v = verdicts.get(i)
        if v is None:
            continue  # its batch did not run: reported L51 above
        if not v["ok"]:
            rep.fail(where(lane.path, lane.line), "L86", f"{st} seed {seed} ({f.outcome}, bind line {f.bind_index + 1}): the emitted record does not kernel-check at theorem {v['theorem'] or 't'}: {v['reason'][:220]}")


def lint_lane_controls(stage: str, lane: str, recs: list[Record], controls: list[Control], w: str, rep: Report) -> None:
    """L65 (R8): every Lean lane carries wrong-value controls."""
    keys = {r.key: r for r in recs}
    mine = [c for c in controls if c.header.get("of") in keys]
    if not mine:
        rep.fail(w, "L65", f"Lean lane {stage} {lane} has no wrong-value control")
        return
    sp = _sympy()
    needs, satisfied = [], False
    for r in recs:
        holes = [h.strip() for h in r.header.get("hole", "").split(" ; ") if h.strip()]
        if r.header.get("kind") != "value" or len(holes) != 1:
            continue
        try:
            true_v = lean_hole_value(holes[0])
        except ValueError_:
            continue
        if not (hasattr(true_v, "is_real") and true_v.is_real):
            continue
        needs.append(r.key)
        sides = set()
        for c in mine:
            if c.header.get("of") != r.key:
                continue
            try:
                d = sp.sympify(lean_hole_value(c.header.get("wrong", "")) - true_v)
            except Exception:
                continue
            if d.is_positive:
                sides.add("above")
            elif d.is_negative:
                sides.add("below")
        if sides == {"above", "below"}:
            satisfied = True
    if needs and not satisfied:
        rep.fail(w, "L65", f"numeric value lane {stage} {lane}: no record has controls both above and below its value (records {needs})")


# ---------------------------------------------------------------- driver

def family_files() -> list[Path]:
    return sorted(p for p in TRACES.glob("band-*/*.md"))


def collect(path: Path, rep: Report) -> tuple[list, list, list, list]:
    records, controls, covs, lanes = [], [], [], []
    for b in fenced_blocks(path):
        w = where(path, b.line)
        if b.info == "record":
            try:
                header, raw = split_header(b)
            except ValueError as exc:
                rep.fail(w, "L01", str(exc))
                continue
            records.append(Record(path, b.line, header, raw))
        elif b.info == "control":
            try:
                header, body = split_header(b)
            except ValueError as exc:
                rep.fail(w, "L60", str(exc))
                continue
            controls.append(Control(path, b.line, header, body))
        elif b.info == "coverage":
            covs.append(parse_coverage(b, rep))
        elif b.info == "lane" and CFG.v2:
            lanes.append(LN.parse_lane(path, b.line, b.text))
        elif b.info.split()[:1] and b.info.split()[0] in {"python", "lean", "py", "lean4"}:
            rep.fail(w, "L80", f"fenced `{b.info}` block outside a record or control: unverified code")
        elif "<|tool|>" in b.text:
            rep.fail(w, "L81", "text with <|tool|> outside a ```record block")
    return records, controls, covs, lanes


FLOOR_BODY = "import Mathlib\ntheorem t : True := trivial"


def lean_phase(records: list, controls: list, args, rep: Report, *, host: str | None = None, cache_root: Path | None = None) -> dict:
    """Run every Lean job (records, uniqueness/verdict jobs, controls) and
    report L50-L52, L56, L57, L64. Returns {(kind, text): result}."""
    jobs: list[tuple[str, str]] = []
    uniq: dict = {}
    verd: dict = {}
    abl: dict = {}  # record key -> [(body line, claim-fact ablated body)] (M-10)
    by_parent: dict = {}
    for c in controls:
        by_parent.setdefault(c.header.get("of"), []).append(c)
    lean_recs = [r for r in records if r.header.get("tool") == "lean" and r.body]
    for r in lean_recs:
        jobs.append(("rec", r.body))
        if CFG.v2 and r.header.get("kind") == "claim":
            abl[r.key] = claim_ablations(r.body, r.guess)
            jobs += [("ablate", text) for _, text in abl[r.key]]
        if not CFG.v2:
            continue
        if r.lane is not None and r.lane.is_op_lane:  # T-405 L-3: the builder statements, never a silent skip
            try:
                v = op_lane_theorem_job(r)
            except EM.EmitError as exc:
                rep.fail(where(r.path, r.line), "L56", f"cannot build the theorems beside a Lean op-lane record: {exc}")
                continue
            if v:
                verd[r.key] = v
                jobs.append(("verd", v[0]))
            continue
        try:
            u = uniqueness_job(r, [c for c in by_parent.get(r.key, []) if r.header.get("kind") == "value"])
            if u:
                uniq[r.key] = u
                jobs.append(("uniq", u[0]))
        except LN.TemplateError as exc:
            rep.fail(where(r.path, r.line), "L57", f"cannot build the uniqueness theorem: {exc}")
        try:
            v = exclusivity_job(r)
            if v:
                verd[r.key] = v
                jobs.append(("verd", v[0]))
        except LN.TemplateError as exc:
            rep.fail(where(r.path, r.line), "L56", f"cannot build the exclusivity theorems: {exc}")
    jobs += [("ctl", c.body) for c in controls]
    results: dict = {}
    if args.no_lean:
        rep.incomplete.append(f"Lean not run: {len(jobs)} bodies unchecked (--no-lean)")
        return results
    env, why = lean_env() if not host else (None, f"host override {host}")
    if host:
        probe = run_lean(FLOOR_BODY, host=host)
        ran, why = lean_ran(probe)
        if ran:
            env = f"override:{host}"
    cache = Cache(None if args.no_cache else (cache_root or DEFAULT_CACHE), env)
    if env is None:
        # REVIEW-1 B-4: the host is down. Nothing is run, nothing is cached, and
        # every Lean body is reported as not checked.
        print(f"lean: HOST DOWN ({why}); {len(jobs)} bodies NOT RUN", file=sys.stderr)
        for kind, text in jobs:
            results[(kind, text)] = {"rc": 255, "out": f"not run: {why}", "lean_ms": None}
    else:
        todo = []
        for kind, text in dict.fromkeys(jobs):
            hit = cache.get("lean", text)
            if hit is not None:
                results[(kind, text)] = hit
            else:
                todo.append((kind, text))
        print(f"lean: {len(set(jobs))} bodies, {len(todo)} to run, {len(set(jobs)) - len(todo)} cached, {cache.forged} cache entries failed the MAC", file=sys.stderr)
        floor = None
        if todo:
            # A cold host (Mathlib not yet in the page cache after a reboot) can miss the cap once, so the floor
            # gets a second try. A floor that never ran is one L51 for the run, not an L52 on every body.
            for _ in range(2):
                fr = run_lean(FLOOR_BODY, host=host)
                ran, floor_why = lean_ran(fr)
                if ran:
                    floor = fr.get("lean_ms")
                    break
            print(f"lean: import floor {floor} ms", file=sys.stderr)
            if floor is None:
                rep.fail("lean-floor", "L51", f"the import floor was not measured ({floor_why}): no body's kernel time is known, and no result is cached")
        with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futs = {pool.submit(run_lean, text, host): (kind, text) for kind, text in todo}
            for i, fut in enumerate(cf.as_completed(futs), 1):
                kind, text = futs[fut]
                res = fut.result()
                res["floor_ms"] = floor
                results[(kind, text)] = cache.put("lean", text, res) if floor is not None else res
                if i % 25 == 0:
                    print(f"lean: {i}/{len(todo)}", file=sys.stderr)
        # a body over budget under 4-way load is re-measured alone once
        budget = {}  # body -> the least budget of the records that carry it
        for r in lean_recs:
            b = record_budget_ms(r)
            budget[r.body] = min(budget[r.body], b) if r.body in budget else b
        for kind, text in list(results):
            res = results[(kind, text)]
            if kind == "rec" and CFG.v2 and kernel_ms(res) is not None and kernel_ms(res) > budget[text]:
                again = run_lean(text, host=host)
                again["floor_ms"] = res.get("floor_ms")
                if lean_ran(again)[0] and kernel_ms(again) is not None and kernel_ms(again) < kernel_ms(res):
                    results[(kind, text)] = cache.put("lean", text, again)
    # ---- verdicts
    for r in lean_recs:
        res = results[("rec", r.body)]
        r.lean_result = res
        for rule, msg in record_lean_findings(res, record_budget_ms(r)):
            rep.fail(where(r.path, r.line), rule, msg)
        if r.header.get("kind") == "claim":
            for ln, text in abl.get(r.key, []):
                ares = results[("ablate", text)]
                if not lean_ran(ares)[0]:
                    rep.fail(where(r.path, r.line), "L51", f"claim-fact ablation of body line {ln} not checked: {lean_ran(ares)[1]}")
                elif lean_verdict(ares)[0]:
                    rep.fail(where(r.path, r.line), "L58", f"body line {ln} states a guess number, and the proof still checks without it: a dead `have`/`obtain` grounds no claim guess (REVIEW-2 M-10)")
    for key, (text, names, cmap) in uniq.items():
        r = next(x for x in lean_recs if x.key == key)
        w = where(r.path, r.line)
        res = results[("uniq", text)]
        ran, why = lean_ran(res)
        if not ran:
            rep.fail(w, "L51", f"uniqueness theorem not checked: {why}")
            for c in cmap.values():
                rep.fail(where(c.path, c.line), "L51", f"refutation not checked: {why}")
            continue
        ok_u, why_u = theorem_ok(res, text, "u")
        if not ok_u:
            rep.fail(w, "L57", f"the uniqueness theorem u does not kernel-check: {why_u}")
        ok_t, why_t = theorem_ok(res, text, "ht")
        if not ok_t:
            rep.fail(w, "L57", f"the statement elaborates a hole at another type than `hole-type:`, so u pins it only among that type's values (ht, REVIEW-2 B-2): {why_t}")
        for name, c in cmap.items():
            ok_c, why_c = theorem_ok(res, text, name)
            if not ok_c:
                rep.fail(where(c.path, c.line), "L64", f"the refutation ¬ S[{c.header.get('wrong')}] built from u does not kernel-check: {why_c}")
    for key, (text, names) in verd.items():
        r = next(x for x in lean_recs if x.key == key)
        res = results[("verd", text)]
        ran, why = lean_ran(res)
        if not ran:
            rep.fail(where(r.path, r.line), "L51", f"verdict refutations not checked: {why}")
            continue
        for name in names[1:]:
            ok, why = theorem_ok(res, text, name)
            if not ok:
                if name in ("u", "ht"):  # a Lean op lane's `u`/`ht` ride in its verdict job (T-405 L-3)
                    rep.fail(where(r.path, r.line), "L57", f"the uniqueness theorem {name} does not kernel-check: {why}")
                    continue
                if name == "w":
                    what = "the hypotheses are not shown satisfiable at this instance (w)"
                elif name.startswith("ht"):
                    what = f"a refuted outcome's statement elaborates a hole at another type than its `hole-type:` ({name}, REVIEW-2 B-2)"
                else:
                    what = f"another outcome's statement is not refuted at this instance ({name})"
                rep.fail(where(r.path, r.line), "L56", f"{what}: {why}")
    return results


def record_budget_ms(rec) -> int:
    """The L52 budget of a record: its lane's `kernel-budget:` when the lane is one of KERNEL_BUDGET_LANES, else
    KERNEL_BUDGET_MS."""
    lane = getattr(rec, "lane", None)
    got = lane.kernel_budget() if lane is not None else None
    if got is None or not all(k in KERNEL_BUDGET_LANES for k in lane.keys):
        return KERNEL_BUDGET_MS
    return got[0]


def record_lean_findings(res: dict, budget_ms: int = KERNEL_BUDGET_MS) -> list:
    """L50-L52 for one record body's Lean result; `budget_ms` is the record's L52 budget (`record_budget_ms`)."""
    ran, why = lean_ran(res)
    if not ran:
        return [("L51", f"record not checked: {why}")]
    out = []
    ok, why = lean_verdict(res)
    if not ok:
        out.append(("L50", f"Lean rejected the record: {why}"))
    else:
        # R-1: the response is the kernel output, so a record that prints a
        # message trains it (maintainer 2026-10-05: no record trains a warning;
        # admission refuses it as `lean_response_not_empty`). The unused-
        # variable exception of `lean_verdict` holds only for the theorems
        # checked beside `t`.
        said = [m for m in parse_lean_output(res["out"])["msgs"] if m["sev"] in ("warning", "info")]
        if said:
            out.append(("L50", f"the record prints a kernel message, which R-1 would train as its response: "
                               f"{said[0]['text'].splitlines()[0][:200]}"))
    km = kernel_ms(res)
    if CFG.v2 and km is not None and km > budget_ms:
        out.append(("L52", f"kernel time {km} ms (wall {res['lean_ms']} ms minus the import floor {res.get('floor_ms')} ms) exceeds the {budget_ms} ms budget (§5.5)"))
    if CFG.v2 and km is None and ok and res.get("floor_ms") is not None:
        # with no floor the run already fails once, under L51 `lean-floor`
        out.append(("L52", "no kernel time was measured for this body"))
    return out


def claim_ablations(body: str, guess: str) -> list:
    """(body line, ablated body) per `have`/typed `obtain` line of a claim body
    that states a number of the guess the statement does not. The claim fact
    grounds the guess only if the proof needs it: the ablated body, without
    that line, must FAIL in Lean (REVIEW-2 M-10: `have h1 : (22 : ℝ) ≤ 22 :=
    le_refl _` that nothing uses grounded 22). Lean's unused-variable linter
    does not report an unused tactic `have`, so the check is semantic.
    A guess number is compared in its merged reading (T-405 L-1: the guess
    `21,609 ∣ n^2` wants 21609, the number Lean writes)."""
    lines = body.split("\n")
    sig = lean_signature(body)
    if sig is None:
        return []
    stated = set(LN.lean_numbers(sig[1]))
    wanted = {qn.merged for qn in LN.question_numbers(guess)} - stated - {"0", "1"}
    out = []
    for i, ln in enumerate(lines):
        if claim_fact(ln) and set(LN.lean_numbers(ln)) & wanted:
            out.append((i + 1, "\n".join(lines[:i] + lines[i + 1:])))
    return out


def kernel_ms(res: dict) -> int | None:
    if res.get("lean_ms") is None or res.get("floor_ms") is None:
        return None
    return max(0, res["lean_ms"] - res["floor_ms"])


def record_key_findings(records: list, controls: list, rep: Report) -> None:
    """L16: one record per (stage, lane, seed, source). The lane is part of
    the key because two generators of one stage draw at the same seed (STYLE
    §6.5). `rec.key` (stage/seed/source) stays the address a control's `of:`
    names; a control whose address names records of two lanes fails."""
    keys: dict = {}
    by_address: dict = {}
    for rec in records:
        if not rec.key:
            continue  # the record failed L01/L02/L10 before its key was read
        k = (rec.header.get("stage"), rec.header.get("lane"), rec.header.get("seed"), rec.header.get("source"))
        if k in keys:
            rep.fail(where(rec.path, rec.line), "L16", f"duplicate record key {'/'.join(map(str, k))}")
        keys[k] = rec
        by_address.setdefault(rec.key, []).append(rec)
    for ctl in controls:
        named = by_address.get(ctl.header.get("of"), [])
        if len(named) > 1:
            rep.fail(where(ctl.path, ctl.line), "L16", f"`of: {ctl.header.get('of')}` names {len(named)} records "
                     f"(lanes {sorted(r.header.get('lane') for r in named)}): two generators draw at this seed (§6.5)")


def lint_run(files: list, args, rep: Report, *, full_run: bool, do_coverage: bool, fixture: bool = False) -> dict:
    bank = parse_phrases()
    sampler = Sampler()
    per_file: dict = {}
    all_records, all_controls, all_covs, all_lanes = [], [], [], []
    for path in files:
        records, controls, covs, lanes = collect(path, rep)
        per_file[path] = (records, controls)
        all_records += records
        all_controls += controls
        all_covs += covs
        all_lanes += lanes
    sec8: dict = {}
    lanes_by = index_lanes(all_lanes, rep, fixture) if CFG.v2 else {}
    raw_counts: dict = {}
    if CFG.v2 and not fixture:  # the fixture's lanes are no curriculum lanes: the ledger does not list them
        raw_fails, raw_counts = raw_lane_findings(all_lanes, read_raw_ledger(), full_run)
        for w, msg in raw_fails:
            rep.fail(w, "L100", msg)
    missing: set = set()
    for rec in all_records:
        if "expect-fail" in rec.header and not fixture:
            rep.fail(where(rec.path, rec.line), "L01", "`expect-fail:` belongs to the self-test fixture only")
        lint_record_common(rec, rep, sampler, bank, sec8, dual=is_dual(lanes_by, rec.header.get("stage"), rec.header.get("lane")))
        resolve_record(rec, lanes_by, rep)
        if rec.body and rec.header.get("tool") == "python":
            lint_python_static(rec, rep, lanes_by.get((rec.header.get("stage"), rec.header.get("lane"), "python")))
        elif rec.body and rec.header.get("tool") == "lean":
            lint_lean_static(rec, rep)
        if CFG.v2 and rec.body:
            lint_record_lane(rec, lanes_by, rep, missing, bank)
            lint_record_fill(rec, rep, is_dual(lanes_by, rec.header.get("stage"), rec.header.get("lane")))
            if rec.lane is not None:
                try:
                    answer = sampler.draw(rec.header["stage"], int(rec.header["seed"]), rec.header.get("lane"))["answer"] if rec.header.get("source") == "sampler" else fold_dashes(rec.guess)
                except Exception:
                    answer = None
                if answer is not None:
                    for hit in record_predicate_hits(rec, answer):
                        rep.fail(where(rec.path, rec.line), "L66", hit)
    record_key_findings(all_records, all_controls, rep)
    if do_coverage:
        for cov in all_covs:
            stages = cov["stages"] or (sampler.module_stages(cov["module"]) if cov["module"] else [])
            if cov["module"]:
                sampler.module_stages(cov["module"])
            for st in stages:
                try:
                    sampler.draws(st, args.coverage_seeds)
                except Exception as exc:  # reported by lint_coverage when it asks again
                    sampler._cache[("draws", st, args.coverage_seeds)] = exc
    elif CFG.v2:
        for cov in all_covs:
            for r in cov["rows"]:
                for bad in unresolved_citations(r["note"], cov["path"], sec8):
                    rep.fail(where(cov["path"], cov["line"]), "L78", f"coverage row {r['stage']} {r['lane']}: {bad}")
    sampler.release()
    pycache = Cache(None if args.no_cache else DEFAULT_CACHE, None)
    run_python_records([r for r in all_records if r.header.get("tool") == "python" and r.body], rep, pycache)
    results = lean_phase(all_records, all_controls, args, rep)
    lean_by_key = {r.key: r for r in all_records if r.header.get("tool") == "lean"}
    for ctl in all_controls:
        n0 = len(rep.items)
        parent = lean_by_key.get(ctl.header.get("of"))
        if args.no_lean:
            pass
        elif CFG.v2:
            lint_control_v2(ctl, parent, rep, results)
        else:
            lint_control_v1(ctl, parent, rep, results)
        allowed = {"of", "wrong", "note"} | ({"expect-fail"} if fixture else set())
        bad = set(ctl.header) - allowed
        if bad:
            rep.fail(where(ctl.path, ctl.line), "L60", f"unknown control header keys {sorted(bad)}")
        if "wrong" not in ctl.header:
            rep.fail(where(ctl.path, ctl.line), "L60", "control needs `wrong:`")
        ctl.header["_failed"] = len(rep.items) > n0
    notes: list = []
    cov_stats = {}
    if not do_coverage:
        rep.incomplete.append("coverage not checked (--no-coverage)")
    else:
        fills: dict = {}
        cov_stats = lint_coverage(all_covs, all_records, all_controls, sampler, args.coverage_seeds, rep, full_run, lanes_by, sec8, notes, fills if CFG.v2 else None)
        if CFG.v2:
            cov_stats.update(fill_phase(fills, args, rep))
            n_fixed = lint_largest_lines(list(per_file), fills.get("largest", {}), args.coverage_seeds, rep, getattr(args, "rewrite_largest", False), all_records)
            if n_fixed:
                print(f"L92: rewrote {n_fixed} `Largest admitted record` line(s)", file=sys.stderr)
    return {"records": all_records, "controls": all_controls, "covs": all_covs, "lanes": all_lanes, "per_file": per_file, "cov_stats": cov_stats, "notes": notes,
            "raw_lanes": raw_counts}


def summarize(ctx: dict, rep: Report) -> tuple[str, dict]:
    fail_at = {w for w, _, _ in rep.items}
    tot = {"python": [0, 0], "lean": [0, 0], "control": [0, 0], "beside": [0, 0]}
    lines = []
    for path, (records, controls) in ctx["per_file"].items():
        c = {"python": [0, 0], "lean": [0, 0], "control": [0, 0], "beside": [0, 0]}
        for r in records:
            ok = where(r.path, r.line) not in fail_at
            if r.header.get("source") == "beside":
                c["beside"][0] += 1
                c["beside"][1] += ok
                continue
            t = r.header.get("tool", "?")
            if t in c:
                c[t][0] += 1
                c[t][1] += ok
        for ctl in controls:
            c["control"][0] += 1
            c["control"][1] += 0 if ctl.header.get("_failed") else 1
        for k in tot:
            tot[k][0] += c[k][0]
            tot[k][1] += c[k][1]
        rel = path.relative_to(TRACES) if TRACES in path.parents else path
        lines.append(f"  {rel}: python {c['python'][1]}/{c['python'][0]} pass, lean {c['lean'][1]}/{c['lean'][0]} pass, beside exemplars {c['beside'][1]}/{c['beside'][0]} pass, controls {c['control'][1]}/{c['control'][0]} pass")
    return "\n".join(lines), tot


def write_census(path: Path, rep: Report, ctx: dict) -> None:
    """Per family file, per rule: violation counts (the scoping table for the
    family agents)."""
    rules: dict = {}
    files: dict = {}
    for w, rule, _ in rep.items:
        f = w.rsplit(":", 1)[0]
        files.setdefault(f, {}).setdefault(rule, 0)
        files[f][rule] += 1
        rules[rule] = rules.get(rule, 0) + 1
    order = sorted(rules, key=lambda r: (r[0], int(re.sub(r"\D", "", r) or 0)))
    out = [f"# Lint v2 violation census ({'v2' if CFG.v2 else 'v1'} rules)", "",
           f"Total violations: {len(rep.items)} across {len(files)} files. Columns are rule ids (STYLE.md §10).", ""]
    out.append("| file | " + " | ".join(order) + " | total |")
    out.append("|---|" + "---:|" * (len(order) + 1))
    for f in sorted(files):
        row = files[f]
        name = f.split("traces/", 1)[-1]
        out.append(f"| {name} | " + " | ".join(str(row.get(r, "")) for r in order) + f" | {sum(row.values())} |")
    out.append("| **all** | " + " | ".join(str(rules[r]) for r in order) + f" | {len(rep.items)} |")
    out.append("")
    out.append("## First message per (file, rule)")
    out.append("")
    seen = set()
    for w, rule, msg in rep.items:
        f = w.rsplit(":", 1)[0].split("traces/", 1)[-1]
        if (f, rule) in seen:
            continue
        seen.add((f, rule))
        out.append(f"- `{f}` {rule}: {msg.splitlines()[0][:220]}")
    path.write_text("\n".join(out) + "\n")


def print_report(ctx: dict, rep: Report) -> int:
    for f in rep.failures:
        print(f)
    over = [r for r in ctx["records"] if r.header.get("_tokens", 0) > TOKEN_SOFT_CAP]
    lanes_over: dict = {}
    for r in over:
        k = (r.header["stage"], r.header["lane"], r.header["tool"], r.header.get("source"))
        lanes_over[k] = max(lanes_over.get(k, 0), r.header["_tokens"])
    print(f"\n== WARNING: records over {TOKEN_SOFT_CAP} SmolLM2 tokens (admitted; the batcher budgets them, STYLE §9), max per lane:")
    for k, v in sorted(lanes_over.items(), key=lambda kv: (stage_key(kv[0][0]), kv[0][1])):
        print(f"  WARN {k[0]} {k[1]} [{k[2]}, {k[3]}]: {v} tokens")
    if not lanes_over:
        print("  none")
    if ctx["notes"]:
        print("\n== admission predicates (degenerate_instance, template_excluded) over the coverage seeds:")
        for n in ctx["notes"]:
            print(f"  {n}")
    if ctx.get("raw_lanes"):
        print("\n== raw-template Python lanes per band (L100; the count may only go down): in this run / raw-lanes.tsv")
        print("  " + ", ".join(f"band {b} {n}/{base}" for b, (n, base) in ctx["raw_lanes"].items()))
    per_file, tot = summarize(ctx, rep)
    print("\n== per file")
    print(per_file)
    print(f"\n== coverage: {ctx['cov_stats']}")
    for line in rep.incomplete:
        print(f"INCOMPLETE {line}")
    status = "PASS" if not rep.items and not rep.incomplete else ("FAIL" if rep.items else "INCOMPLETE")
    n_rec = tot["python"][0] + tot["lean"][0]
    n_pass = tot["python"][1] + tot["lean"][1]
    print(f"\nSUMMARY {status} ({'v2' if CFG.v2 else 'v1'} rules): admissible records {n_rec} ({n_pass} pass, {n_rec - n_pass} fail; python {tot['python'][1]}/{tot['python'][0]}, lean {tot['lean'][1]}/{tot['lean'][0]}), "
          f"beside design exemplars (NOT admissible) {tot['beside'][1]}/{tot['beside'][0]}, controls {tot['control'][1]}/{tot['control'][0]}, violations {len(rep.items)}")
    return 0 if status == "PASS" else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--rules", choices=["v1", "v2"], default="v2")
    ap.add_argument("--no-lean", action="store_true")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--no-coverage", action="store_true", help="skip coverage (report INCOMPLETE)")
    ap.add_argument("--coverage-seeds", type=int, default=400)
    ap.add_argument("--rewrite-largest", action="store_true", help="L92: rewrite each `Largest admitted record of seeds 1-n: seed S, K tokens` line to the recomputed values")
    ap.add_argument("--jobs", type=int, default=2, help="concurrent Lean checks (default 2; the 3070 has 4 slots shared by every agent, STYLE §11)")
    ap.add_argument("--census", help="write per-file, per-rule violation counts (markdown) to this path")
    args = ap.parse_args()
    CFG.v2 = args.rules == "v2"
    drift = printer_drift()
    if drift:
        print(f"NOTE {drift}", file=sys.stderr)
    if args.self_test:
        return self_test(args)
    files = [Path(f).resolve() for f in args.files] or family_files()
    rep = Report()
    ctx = lint_run(files, args, rep, full_run=not args.files, do_coverage=not args.no_coverage)
    if args.census:
        write_census(Path(args.census), rep, ctx)
    return print_report(ctx, rep)


def self_test(args) -> int:
    """Lint the fixture; every block must fail with the rule its `expect-fail:`
    names (or pass, for `none`). Then the host-down case (REVIEW-1 B-4): with
    the Lean host unreachable, every Lean record and control must be reported
    L51, and nothing may be written to the cache."""
    rep = Report()
    fixture = SELF_TEST if CFG.v2 else SELF_TEST_V1
    ctx = lint_run([fixture], args, rep, full_run=False, do_coverage=False, fixture=True)
    by_where: dict = {}
    for w, rule, msg in rep.items:
        by_where.setdefault(w, []).append((rule, msg))
    blocks = [(r.path, r.line, r.header.get("expect-fail", "")) for r in ctx["records"]]
    blocks += [(c.path, c.line, c.header.get("expect-fail", "")) for c in ctx["controls"]]
    blocks += [(lane.path, lane.line, lane.header.get("expect-fail", "")) for lane in ctx["lanes"]]
    blocks += [(cv["path"], cv["line"], cv.get("expect-fail", "")) for cv in ctx["covs"]]
    ok_all, n = True, 0
    for path, line, want in sorted(blocks, key=lambda b: b[1]):
        w = where(path, line)
        got = by_where.get(w, [])
        rules = sorted({r for r, _ in got})
        if not want:
            want = "none"
        hit = (not rules) if want == "none" else all(x in rules for x in want.split())
        ok_all &= hit
        n += 1
        print(f"{'CAUGHT' if hit else 'MISSED'} {w} expect {want} got {rules}")
        for r, m in got:
            print(f"    {r} {m.splitlines()[0][:200]}")
    stray = sorted({w for w in by_where} - {where(p, l) for p, l, _ in blocks})
    for w in stray:
        ok_all = False
        print(f"STRAY {w}: {by_where[w]}")
    # ---- host down (REVIEW-1 B-4 and §3 HD)
    import shutil

    tmp_cache = Path(tempfile.mkdtemp(prefix="lint-hostdown-"))
    hd = Report()
    lean_recs = [r for r in ctx["records"] if r.header.get("tool") == "lean"]
    down_args = SimpleNamespace(**{**vars(args), "no_lean": False, "no_cache": False})
    down = lean_phase(lean_recs, ctx["controls"], down_args, hd, host="nobody@host.invalid", cache_root=tmp_cache)
    for ctl in ctx["controls"]:
        (lint_control_v2 if CFG.v2 else lint_control_v1)(ctl, next((r for r in lean_recs if r.key == ctl.header.get("of")), None), hd, down)
    got51 = {w for w, rule, _ in hd.items if rule == "L51"}
    want51 = {where(r.path, r.line) for r in lean_recs}
    failed_ctl = {w for w, _, _ in hd.items}
    ctl_passed = [where(c.path, c.line) for c in ctx["controls"] if where(c.path, c.line) not in failed_ctl]
    written = list(tmp_cache.glob("*.json"))
    hd_ok = want51 <= got51 and not written and not ctl_passed
    shutil.rmtree(tmp_cache, ignore_errors=True)
    print(f"{'CAUGHT' if hd_ok else 'MISSED'} host-down: {len(want51 & got51)}/{len(want51)} Lean records reported L51, {len(ctl_passed)} controls counted as rejected, {len(written)} cache files written")
    ok_all &= hd_ok
    if CFG.v2:
        ok_all &= unit_checks()
    print(f"\nSELF-TEST {'PASS' if ok_all else 'FAIL'} ({'v2' if CFG.v2 else 'v1'} rules): {n} fixture blocks + host-down")
    return 0 if ok_all else 1


def unit_checks() -> bool:
    """Rules that no real draw of today's generators can trigger, checked on
    constructed inputs so that a broken rule still fails the self-test."""
    cases = []

    class _Stub:  # two generators: generator 1 draws lane c, except at seed 11 where it draws a
        def draws_at(self, st, seed):
            g0 = {7: {"lane": "a", "question": "$1 + 2$", "answer": "3"},
                  9: {"lane": "b", "question": "$1 + 2$", "answer": "3"},
                  11: {"lane": "b", "question": "$1 + 2$", "answer": "3"}}.get(seed) or {"lane": "a", "question": "$5 + 6 + 7$", "answer": "18"}
            g1 = {"lane": "a", "question": "$3 + 4$", "answer": "7"} if seed == 11 else {"lane": "c", "question": "$3 + 4$", "answer": "7"}
            return [g0, g1]
    two = LN.compile_predicate("len(n) == 2")
    cases.append(("L66 a held-out seed where the predicate fires is evidence",
                  held_out_fires(two, "s", ["a"], "held-out seed 7", 4, _Stub()) == ([7], [])))
    f, m = held_out_fires(two, "s", ["a"], "held-out seed 8; held-out seed 9; held-out seed 3", 4, _Stub())
    cases.append(("L66 a cited seed that does not fire, of another lane, or inside 1..n is not",
                  f == [] and [x for x, _ in m] == [3, 8, 9]))
    cases.append(("L66 no citation, no evidence", held_out_fires(two, "s", ["a"], "fires 0/400", 4, _Stub()) == ([], [])))
    cases.append(("L66 §6.5 a held-out seed is drawn from every generator: lane a of generator 1 fires at seed 11",
                  held_out_fires(two, "s", ["a"], "held-out seed 11", 4, _Stub()) == ([11], [])))
    cases.append(("L08 x-y is ambiguous", bool(ambiguous_hyphens("x-y"))))
    cases.append(("L08 2-adic is ambiguous", bool(ambiguous_hyphens("2-adic"))))
    cases.append(("L08 negative-D, first-order, 10->2 are not", not any(ambiguous_hyphens(t) for t in ("negative-D", "first-order", "10->2", "n-1"))))
    cases.append(("L12 v2 (R-10): the expected question of a single-tool lane is the draw's question",
                  expected_question("Find $x$.", 7, "python", parse_phrases(), dual=False) == "Find $x$."))
    cases.append(("L12 T-012: the expected question of a dual lane ends with its tool's identifier line",
                  expected_question("Find $x$.", 7, "python", parse_phrases(), dual=True) == "Find $x$.\nUse Python."
                  and expected_question("Find $x$.", 8, "lean", parse_phrases(), dual=True) == "Find $x$.\nUse Lean."))
    cases.append(("L12 T-012: a dual-lane beside question without its identifier line does not strip; with it, it does",
                  strip_phrase("Find $x$.", 7, "lean", parse_phrases(), dual=True) is None
                  and strip_phrase("Find $x$.\nUse Python.", 7, "lean", parse_phrases(), dual=True) is None
                  and strip_phrase("Find $x$.\nUse Lean.", 7, "lean", parse_phrases(), dual=True) == "Find $x$."))
    for bad in ("\\{0, 1\\}", "x != 2", "(3,6)", "110836", "no integer solutions", "[[34,−51],[−63,144]]"):
        cases.append((f"L19 {bad!r} is not canonical", bool(NT.notation_errors(bad))))
    for good in ("(7,791, 9,400, 12,209)", "{0, 1, 4}", "−1/3", "no solution", "1,476", "2,052.13", "[[34, −51], [−63, 144]]"):
        cases.append((f"L19 {good!r} is canonical", not NT.notation_errors(good)))
    cases.append(("L19 render", NT.render(Fraction(-7, 3), "rational") == "−7/3" and NT.render({3, -1, 10000}, "set") == "{−1, 3, 10,000}"))
    cases.append(("L51 exit 1 with no Lean message is not run", not lean_ran({"rc": 1, "out": "bash: lake: command not found"})[0]))
    cases.append(("L51 the 180 s cap is not run", not lean_ran({"rc": 124, "out": ""})[0]))
    cases.append(("L51 ssh failure is not run", not lean_ran({"rc": 255, "out": "ssh: connect to host 3070 port 22: No route to host"})[0]))
    cases.append(("L51 a tagged Lean error counts as run", lean_ran({"rc": 1, "out": "/tmp/x.lean:2:30: error(lean.synthInstanceFailed): failed"})[0]))
    slow = {"rc": 0, "out": "'t' does not depend on any axioms\nlean_check: lean_ms=15000", "lean_ms": 15000, "floor_ms": 3000}
    cases.append(("L52 a 12 s kernel is over budget", any(rule == "L52" for rule, _ in record_lean_findings(slow))))
    fast = {"rc": 0, "out": "'t' does not depend on any axioms\nlean_check: lean_ms=4000", "lean_ms": 4000, "floor_ms": 3000}
    cases.append(("L52 a 1 s kernel passes", not record_lean_findings(fast)))
    no_ms = {"rc": 0, "out": "'t' does not depend on any axioms", "lean_ms": None, "floor_ms": 3000}
    cases.append(("L52 a body with no time under a measured floor fails", any(rule == "L52" for rule, _ in record_lean_findings(no_ms))))
    warns = {"rc": 0, "out": "/tmp/x.lean:2:10: warning: Variable name `h1` is not explicitly referenced\n't' does not depend on any axioms\nlean_check: lean_ms=4000", "lean_ms": 4000, "floor_ms": 3000}
    cases.append(("L50 a record that prints an unused-variable warning fails (R-1 would train it)", any(rule == "L50" for rule, _ in record_lean_findings(warns))))
    no_floor = dict(fast, floor_ms=None)
    cases.append(("L52 no floor is the run's L51, not a per-body L52", not record_lean_findings(no_floor)))

    # W-15: a lane's own kernel budget, allowed only on the lanes of KERNEL_BUDGET_LANES
    def budget_lane(stage, lane, budget, tool="lean"):
        return LN.parse_lane(Path("unit.md"), 1, "\n".join((f"stage: {stage}", f"lane: {lane}", f"tool: {tool}",
                                                             "kind: value", "hole-type: ℕ", "op: derangement_count(n1)",
                                                             f"kernel-budget: {budget}")))

    def l52_lane(lane):
        r = Report()
        lint_lane_block(lane, r)
        return [m for _, ru, m in r.items if ru == "L52"]

    def kms(ms):
        return {"rc": 0, "out": f"'t' does not depend on any axioms\nlean_check: lean_ms={ms}", "lean_ms": ms, "floor_ms": 3000}

    rook = budget_lane("15.9", "rook_forbidden_diagonal", "45000 ms (measured worst 21834 ms, n = 7 on the 3070)")
    other = budget_lane("15.9", "derangements_inclusion_exclusion", "45000 ms (measured worst 21834 ms, n = 7 on the 3070)")
    rook_rec, other_rec = Record(Path("unit"), 1, {}, "", lane=rook), Record(Path("unit"), 1, {}, "", lane=other)
    cases.append(("L52 W-15: a ruled lane declares its own budget", not rook.errors and not l52_lane(rook)
                  and rook.kernel_budget() == (45000, 21834)))
    cases.append(("L52 W-15: a ruled lane's record is judged against its budget: 20 s passes, 50 s fails",
                  record_budget_ms(rook_rec) == 45000 and not record_lean_findings(kms(23000), record_budget_ms(rook_rec))
                  and any(ru == "L52" for ru, _ in record_lean_findings(kms(53000), record_budget_ms(rook_rec)))))
    cases.append(("L52 W-15: the raise on any other lane fails, and its records keep the global budget",
                  any("which no ruling allows" in m for m in l52_lane(other)) and record_budget_ms(other_rec) == KERNEL_BUDGET_MS
                  and any(ru == "L52" for ru, _ in record_lean_findings(kms(23000), record_budget_ms(other_rec)))))
    cases.append(("L52 W-15: a budget not above the global one fails",
                  any("is not above" in m for m in l52_lane(budget_lane("15.9", "rook_forbidden_diagonal",
                                                                         "9000 ms (measured worst 8000 ms, x)")))))
    cases.append(("L52 W-15: a budget with no margin over its measured worst is a parse error",
                  any("no margin" in e for e in budget_lane("15.9", "rook_forbidden_diagonal",
                                                            "45000 ms (measured worst 45000 ms, x)").errors)))
    cases.append(("L52 W-15: a budget without its measured worst, or on a Python lane, is a parse error",
                  bool(budget_lane("15.9", "rook_forbidden_diagonal", "45000 ms").errors)
                  and any("not one" in e for e in budget_lane("15.9", "rook_forbidden_diagonal",
                                                              "45000 ms (measured worst 1 ms, x)", tool="python").errors)))

    def l58(guess: str, body: str, q: str) -> bool:
        rec = Record(Path("unit"), 1, {"kind": "claim"}, "", question=q, body=body, guess=guess, qtext=q)
        r = Report()
        sline = next(l for l in body.split("\n") if l.startswith("theorem t"))
        lint_lean_forms(rec, sline, LN.split_signature(sline)[1], [], "unit", r)
        return any(rule == "L58" for _, rule, _ in r.items)

    def l54_claim(body: str, holes: list) -> bool:
        rec = Record(Path("unit"), 1, {"kind": "claim"}, "", tool="lean", body=body, guess="", holes=holes)
        r = Report()
        lint_lean_static(rec, r)
        return any(rule == "L54" for _, rule, _ in r.items)

    f1 = "import Mathlib\ntheorem t (n : ℤ) (h1 : 147 ∣ n) : 21609 ∣ n ^ 2 := by\n  rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]\n  exact pow_dvd_pow_of_dvd h1 2"
    cases.append(("L54 F-1 (maintainer 2026-10-05) a claim hole in the statement is stated", not l54_claim(f1, ["21609"])))
    tactic_only = f1.replace(": 21609 ∣ n ^ 2 :=", ": 147 ^ 2 ∣ n ^ 2 :=")
    cases.append(("L54 a claim hole only inside a `rw [show …]` tactic is stated nowhere", l54_claim(tactic_only, ["21609"])))
    cube = "import Mathlib\ntheorem t : ∀ n : ℤ, n ^ 3 % 9 = 0 ∨ n ^ 3 % 9 = 1 ∨ n ^ 3 % 9 = 8 := by\n  decide +kernel"
    cases.append(("L58 a set guess `{0,1,8}` reads as three numbers, all in the body",
                  not l58("n^3 mod 9 in {0,1,8}", cube, "Which residues can n^3 take mod 9?")))
    cases.append(("L58 a guess number in neither the question nor the body", l58("42", cube, "Which residues can n^3 take mod 9?")))
    try:
        LN.compile_predicate("__import__('os').system('true')")
        cases.append(("L66 a predicate cannot call builtins", False))
    except LN.PredicateError:
        cases.append(("L66 a predicate cannot call builtins", True))
    cases.append(("L66 predicate over q, a, n", LN.compile_predicate("any(x == 0 for x in n) and search('c=0', q)")("A=[[1,2],[3,4]], c=0", "x")))
    cases.append(("m-10 vendored printer keeps one generator parenthesis", canonical_python("print(any((x for x in r)))") == "print(any(x for x in r))"))

    def l21(body: str) -> bool:
        r = Report()
        lint_python_static(Record(Path("unit"), 1, {}, "", tool="python", body=body), r)
        return any(rule == "L21" for _, rule, _ in r.items)

    cases.append(("N-149 L21 fails a comparison under `not` printed bare, and passes it in parentheses",
                  l21("print(not (not P) != (not Q))") and not l21("print(not ((not P) != (not Q)))")
                  and l21("print(not (P <= Q) <= R)") and not l21("print(not ((P <= Q) <= R))")))
    # ---- v2.1 (A1b): one case per linter bug the phase-B agents reported, each false under v2
    sp = _sympy()
    try:
        top = lean_hole_value("⊤")
    except ValueError_:
        top = None
    cases.append(("bug 1 (G4) the hole `⊤` reads as oo", top == sp.oo))
    cases.append(("bug 1 a `⊤` hole equals the guess `undefined` read as oo, and not 5", top is not None and same(read_guess("undefined", "label", "undefined => oo"), top, "label") and not same(sp.Integer(5), top, "int") and not same(-sp.oo, top, "expr")))
    fails, inc = module_partition_findings("m.py", [(["1.1"], "a.md:1"), (["1.2"], "b.md:1")], ["1.1", "1.2", "1.3"], True, set())
    cases.append(("bug 2 (G4, G5, G8) L77 reports a missing substage when every declaring file is in the run", any("1.3" in m for _, m in fails) and not inc))
    fails, inc = module_partition_findings("m.py", [(["1.1"], "a.md:1")], [], False, {Path("b.md")})
    cases.append(("bug 2 L77 is incomplete, not failed, when a declaring file is missing from the run", not fails and inc and "b.md" in inc[0]))
    cases.append(("bug 2 L77 is complete when the run holds every declaring file", l77_complete(False, {Path("/x/a.md"), Path("/x/b.md")}, {Path("/x/a.md"), Path("/x/b.md"), Path("/x/c.md")})
                  and not l77_complete(False, {Path("/x/a.md"), Path("/x/b.md")}, {Path("/x/a.md")}) and l77_complete(True, set(), set())))
    try:
        over = LN.match_template("print(#q1 * #q2 * #q3)", "print(3 * 4)", [], LN.question_numbers("Find 3 × 4."))
        cases.append(("bug 3 (G1) a `#qN` beyond the question's numbers is no match, not an error", over is None))
    except LN.TemplateError:
        cases.append(("bug 3 (G1) a `#qN` beyond the question's numbers is no match, not an error", False))
    try:
        gen = LN.compile_predicate("any(x == n[0] * n[1] for x in n)")("Find 3 × 4 = 12.", "12")
    except Exception:
        gen = None
    cases.append(("bug 4 (G6) a generator expression in a predicate reads n", gen is True))
    cases.append(("bug 5 (G6) digits inside identifiers are not question numbers", [q.merged for q in LN.question_numbers("Given y0 = 3, t1..t4, add4(3) and H3: A2B2 = 5, n=7")] == ["3", "3", "5", "7"]))
    cases.append(("bug 5 a LaTeX command or a subscript does not make a name", [q.merged for q in LN.question_numbers(r"$x\le5$, $2\cdot9^2$, $v_2(12)$")] == ["5", "2", "9", "2", "2", "12"]))
    cases.append(("bug 8 (G2) the plane dimension never grounds a question number; a matrix dimension does", LN.statement_numbers("theorem t (A B : EuclideanSpace ℝ (Fin 2)) (M : Matrix (Fin 3) (Fin 3) ℚ) : dist A B = 2 := by") == ["3", "3", "2"]
                  and "2" not in LN.statement_numbers("theorem t (A : EuclideanSpace ℝ (Fin 2)) : dist A A = 0 := by")))
    try:
        LN.match_template("sq_nonneg (x ± $1)", "sq_nonneg (x - 11)", [], [])
        retired = False
    except LN.TemplateError:
        retired = True
    cases.append(("v2.2 `$k` and `±` (the `hints:` slots) are retired: a template that uses one is an error", retired))
    arg = "theorem t : IsLeast (f '' Set.Icc #(1) #(2)) ?(1) := by"
    cases.append(("item d `#(k)` and `?(k)` parenthesize exactly the negative argument literals",
                  bool(LN.match_template(arg, "theorem t : IsLeast (f '' Set.Icc (-2) 0) (-7) := by", ["-7"], []))
                  and bool(LN.match_template(arg, "theorem t : IsLeast (f '' Set.Icc 2 5) 7 := by", ["7"], []))
                  and not LN.match_template(arg, "theorem t : IsLeast (f '' Set.Icc (2) 5) 7 := by", ["7"], [])
                  and not LN.match_template(arg, "theorem t : IsLeast (f '' Set.Icc -2 0) (-7) := by", ["-7"], [])
                  and not LN.match_template(arg, "theorem t : IsLeast (f '' Set.Icc (-2) 0) -7 := by", ["-7"], [])))
    cases.append(("item d a `#(k)` and a `#k` of one k hold one value", bool(LN.match_template("#(1) + #1", "(-2) + -2", [], []))
                  and not LN.match_template("#(1) + #1", "(-2) + -3", [], [])))
    cases.append(("bug 7 (G2) hypotheses other than a defining `x = e` need a witness",
                  needs_witness("theorem t (x : ℝ) (h1 : x < 0) (h2 : 0 < x) : x = 1 := by")
                  and not needs_witness("theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![1, 2; 3, 4]) : A.det = -2 := by")
                  and not needs_witness("theorem t : ∀ x : ℕ, x % 4 = 1 ↔ False := by")))
    cases.append(("bug 7 the witness theorem states the binders' hypotheses", witness_theorem("theorem t (x : ℝ) (h1 : x < 0) (h2 : 0 < x) : x = 1 := by", ["exact ⟨#1, by norm_num, by norm_num⟩"], {"#1": "3"}, [])
                  == "theorem w : ∃ (x : ℝ), (x < 0) ∧ (0 < x) := by\n  exact ⟨3, by norm_num, by norm_num⟩"))
    # item a (L53): template groups, from the draws
    dr = [{"lane": "valid", "template": "T1", "answer": "7", "seed": 1, "question": "q"},
          {"lane": "valid", "template": "T1", "answer": "1", "seed": 2, "question": "q"},
          {"lane": "invalid", "template": "T1", "answer": "Euler invalid", "seed": 3, "question": "q"},
          {"lane": "alone", "template": "T2", "answer": "no solution", "seed": 4, "question": "q"},
          {"lane": "gone", "template": "T2", "answer": "7", "seed": 5, "question": "q"}]
    st_ = {"valid": "record", "invalid": "record", "alone": "record", "gone": "none"}
    b1, b2 = SimpleNamespace(), SimpleNamespace()
    split = group_findings(dr, st_, {"valid": b1, "invalid": b2, "alone": b2}, {})
    cases.append(("item a (L53) two record lanes of one template group in two lane blocks fail", any("share question templates" in m for _, m in split)))
    one = group_findings(dr, st_, {"valid": b1, "invalid": b1, "alone": b2}, {})
    cases.append(("item a (L53) a one-label lane whose template-group mate answers otherwise is not constant", not any(g == ["invalid", "valid"] for g, _ in one)))
    cases.append(("item a (L53) a template group with one answer on every admitted draw fails, a none lane does not rescue it", any(g == ["alone"] and "constant" in m for g, m in one)))
    adm2 = group_findings([d for d in dr if d["lane"] == "valid"], {"valid": "record"}, {"valid": b1}, {("valid", 1): False})
    cases.append(("item a (L53) a group whose admitted draws all answer one value fails", any("constant" in m for _, m in adm2)))
    adm3 = group_findings([d for d in dr if d["lane"] == "valid"], {"valid": "record"}, {"valid": b1}, {("other", 1): False})
    cases.append(("§6.5 (L53) a draw rejected in another generator's lane at the same seed leaves this lane's draw admitted",
                  not any("constant" in m for _, m in adm3)))

    def _rec(lane: str, line: int) -> Record:
        return Record(Path("unit"), line, {"stage": "6.9.1", "lane": lane, "seed": "5", "source": "sampler"}, "", key="6.9.1/5/sampler")

    r16a, r16b = Report(), Report()
    record_key_findings([_rec("exp_mixed", 1), _rec("zero_exponent", 2)], [], r16a)
    record_key_findings([_rec("exp_mixed", 1), _rec("exp_mixed", 2)], [Control(Path("unit"), 3, {"of": "6.9.1/5/sampler"}, "")], r16b)
    cases.append(("§6.5 (L16) two generators' records at one seed are two keys; one lane twice is a duplicate",
                  not r16a.items and [rule for _, rule, _ in r16b.items] == ["L16", "L16"]))

    class _FakeSampler:
        def draws(self, st, n):
            return [{"lane": "l", "question": f"q {i}", "answer": str(i), "seed": i, "template": "T"} for i in range(1, 11)]

    blk = LN.parse_lane(Path("unit"), 1, "stage: 1.1\nlane: l\ntool: python\ndegenerate: n[0] > 3\n---\nprint(1)")
    real_rulings = style_rulings
    try:
        globals()["style_rulings"] = lambda: {"W9": "| W9 2026-09-26 L66 floor waived for 1.1 `l` (unit) | §6.4 |", "W8": "| W8 L66 floor for 2.2 |"}
        for note, want, what in (("", True, "needs the count in the note"),
                                 ("degenerate: 7/10 (§8 B-1)", True, "with only the count still fails (REVIEW-2 M-14: mutation 18)"),
                                 ("degenerate: 7/10 (§8 B-1, maintainer ruling W8)", True, "citing a ruling for another stage fails"),
                                 ("degenerate: 7/10 (§8 B-1, maintainer ruling W9)", False, "passes with the count and a §0 ruling that names L66 and the stage")):
            r = Report()
            lint_block_draws("1.1", blk, {"l": ({"status": "record", "note": note}, "unit:1")}, _FakeSampler(), 10, r, [], {})
            cases.append((f"item m (L66) a predicate that rejects more than half the draws {what}", any(rule == "L66" for _, rule, _ in r.items) == want))
    finally:
        globals()["style_rulings"] = real_rulings

    class _PooledSampler:  # lane l: 7/10 draws have n[0] > 3; lane m: 20 draws, none do
        def draws(self, st, n):
            return ([{"lane": "l", "question": f"q {i}", "answer": str(i), "seed": i, "template": "T"} for i in range(1, 11)]
                    + [{"lane": "m", "question": "q 0", "answer": "0", "seed": 10 + i, "template": "T"} for i in range(1, 21)])

    pooled = LN.parse_lane(Path("unit"), 1, "stage: 1.1\nlane: l m\ntool: python\ndegenerate: n[0] > 3\n---\nprint(1)")
    rows2 = {"l": ({"status": "record", "note": ""}, "unit:1"), "m": ({"status": "record", "note": ""}, "unit:2")}
    r = Report()
    lint_block_draws("1.1", pooled_beside := LN.parse_lane(Path("unit"), 1, "stage: 1.1\nlane: l m\ntool: python\ndegenerate: n[0] > 3\n---\nprint(1)"),
                     {"l": ({"status": "beside", "note": ""}, "unit:1"), "m": ({"status": "record", "note": ""}, "unit:2")}, _PooledSampler(), 30, r, [], {})
    cases.append(("item m (L66) the half floor skips a beside lane (it admits nothing)", not r.items))
    r = Report()
    lint_block_draws("1.1", pooled, rows2, _PooledSampler(), 30, r, [], {})
    cases.append(("item m (L66) the half floor is per lane: 7/10 of lane l fails although the block drops 7/30",
                  any(rule == "L66" and "7/10" in m and " l," in m for _, rule, m in r.items)))
    pooled_ok = LN.parse_lane(Path("unit"), 1, "stage: 1.1\nlane: l m\ntool: python\ndegenerate: n[0] > 8\n---\nprint(1)")
    r = Report()
    lint_block_draws("1.1", pooled_ok, rows2, _PooledSampler(), 30, r, [], {})
    cases.append(("item m (L66) a predicate under half of every lane passes", not r.items))

    class _TwoGenSampler:  # §6.5: lanes l (generator 0) and m (generator 1) share seeds 1..10; the predicate hits only l
        def draws(self, st, n):
            return ([{"lane": "l", "question": f"q {i}", "answer": str(i), "seed": i, "template": "T"} for i in range(1, 11)]
                    + [{"lane": "m", "question": "q 0", "answer": "0", "seed": i, "template": "T"} for i in range(1, 11)])

    r, adm_two = Report(), {}
    lint_block_draws("1.1", pooled, rows2, _TwoGenSampler(), 10, r, [], adm_two)
    cases.append(("§6.5 (L66) a hit is keyed by (lane, seed): lane m's draws at lane l's hit seeds stay admitted",
                  any(rule == "L66" and " l," in m for _, rule, m in r.items) and not any(rule == "L66" and " m," in m for _, rule, m in r.items)
                  and adm_two.get(("1.1", "l", 4)) is False and ("1.1", "m", 4) not in adm_two))
    # ---- v2.2 (S22): bind lines, computed slots, holes, the fill, L84-L86
    def bind_error(text: str) -> bool:
        try:
            LN.parse_bind(text)
            return False
        except LN.TemplateError:
            return True

    cases.append(("v2.2 L82 a bind predicate that reads the answer is an error", bind_error("a == '7' => #1=s1")))
    cases.append(("v2.2 L82 an operator slot takes oN, a run slot a run, a number slot qN/sN/qN.i",
                  bind_error("@1=q1") and bind_error("##1=q1") and bind_error("#1=o1") and not bind_error("search('x', q) => #1=s2 ##2=q3.. @1=o1 #3=q1.2 alt=2")))
    at = LN.QuestionAtoms.of("Solve $x^2 − 5x = −6$ over (119,120,169).")
    cases.append(("v2.2 bind refs: sN keeps the unary minus, qN does not, oN skips it, qN.i reads a comma group",
                  at.value("s3") == "-6" and at.value("q3") == "6" and at.value("s2") == "5" and at.ops == ["**", "-", "="]
                  and at.value("q4.2") == "120" and at.value("s1..s3") == "2, 5, -6" and at.value("q9") is None))
    sel = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: python\ntype: int\nbind: search('twice', q) => #1=s2 #2=s1\nbind: #1=s1 #2=s2\n---\nprint(#1 - #2)")
    cases.append(("v2.2 the first bind line whose predicate holds is the binding",
                  LN.fill_record_body(sel, "From 3, take 10 twice.", "7").body == "print(10 - 3)"
                  and LN.fill_record_body(sel, "From 10, take 3.", "7").body == "print(10 - 3)"))
    r = Report()
    lint_lane_binds(LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: python\ntype: int\nbind: #1=s1 #2=s2\nbind: search('x', q) => #1=s1\n---\nprint(#1 - #2)"), "unit", r)
    msgs = [m for _, rule, m in r.items if rule == "L82"]
    cases.append(("v2.2 L82 a default line that is not last, and a line that leaves a slot unbound", any("last" in m for m in msgs) and any("unbound" in m for m in msgs)))
    cases.append(("v2.2 computed slots: exact rationals, Lean spelling, argument parentheses",
                  LN.Filler(LN.BindLine("", None, {"#1": "s1"}), LN.QuestionAtoms.of("Take 7."), ["3"]).fill("use {= #1 * 2 + ?1}, {(= -#1 / 2)}, {= #q1 // 2}") == "use 17, (-7 / 2), 3"))
    try:
        LN.fill_proof("exact {= undefined_name}", {}, [])
        comp_err = False
    except LN.FillError as exc:
        comp_err = exc.code == "computed_slot"
    cases.append(("v2.2 a computed slot that cannot be evaluated raises, never fills silently", comp_err))
    typ_set, typ_m = "Set ℚ", "Matrix (Fin 2) (Fin 2) ℚ"
    cases.append(("v2.2 holes: sets ascending, ∅, lowest terms, √ and π forms, matrices, ⊤",
                  LN.lean_literal({3, -1, Fraction(1, 2)}, typ_set) == "{-1, 1 / 2, 3}" and LN.lean_literal(set(), typ_set) == "∅"
                  and LN.lean_scalar(_sympy().sqrt(8)) == "2 * √2" and LN.lean_scalar(5 * _sympy().pi / 6) == "5 * π / 6"
                  and LN.lean_literal([[1, Fraction(-2, 4)], [0, 3]], typ_m) == "!![1, -1 / 2; 0, 3]" and LN.lean_scalar(_sympy().oo) == "⊤"))
    cases.append(("v2.2 the open line is a function of the notation used", LN.open_line("∠ A B C = π / 3") == "open EuclideanGeometry Real" and LN.open_line("x = 3") is None))
    cases.append(("v2.2 W2D a claim value in a typed obtain is a stated fact; an untyped obtain states none",
                  claim_fact("  obtain ⟨m, h2⟩ : ∃ m : ℕ, 84 = 12 * m := ⟨7, by norm_num⟩") == "∃ m : ℕ, 84 = 12 * m" and claim_fact("  obtain ⟨m, h2⟩ := h1") is None))
    lz = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: lean\nkind: value\ntype: int\nhole-type: ℕ\nsignature: theorem t : #q1 * #q2 = {= #q1} := by\nproof: (value) => norm_num\n---\n  intro v1 h\n  exact h.symm.trans t")
    r = Report()
    lint_lane_block(lz, r)
    cases.append(("v2.2 L67 a computed slot in a statement fails", any(rule == "L67" and "computed slot" in m for _, rule, m in r.items)))
    ln = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: lean\nkind: value verdict\ntype: int\nhole-type: ℕ\nsignature: theorem t : #q1 * #q2 = ?1 := by\nverdict: none => theorem t : False := by\nproof: (value) => norm_num\n---\n  intro v1 h\n  exact h.symm.trans t")
    r = Report()
    lint_lane_block(ln, r)
    cases.append(("v2.2 L87 an outcome with no proof lines fails", any(rule == "L87" and "'none'" in m for _, rule, m in r.items)))
    def _l67(text):
        r_ = Report()
        lint_lane_typing(LN.parse_lane(Path("unit-op"), 1, text), "unit-op:1", r_)
        return [m for _, rule, m in r_.items if rule == "L67"]
    op_head = "stage: 32.9\nlane: l\ntool: lean\nkind: value verdict\ntype: int\nhole-type: ℕ\n"
    cases.append(("W-LA L56 a Lean op lane's verdict labels are its `type: <label> => label` lines",
                  verdict_labels(LN.parse_lane(Path("unit-op"), 1, "stage: 32.13\nlane: l\ntool: lean\nkind: verdict\n"
                                               "type: yes => label\ntype: no => label\nop: span_membership(d1, d2, d3)")) == {"yes", "no"}))
    cases.append(("W-LA L67 a Lean op lane declares a pattern outcome `=> pattern` and a label `=> label`; a pattern typed label fails",
                  _l67(op_head + "type: rank=2,nullity=$0 => pattern\ntype: singular => label\nop: rank_nullity(d1)") == []
                  and any("pattern outcome has type pattern" in m for m in _l67(op_head + "type: rank=2,nullity=$0 => label\nop: rank_nullity(d1)"))
                  and any("template block" in m for m in _l67(op_head + "type: singular => label\nsignature: theorem t : #q1 = ?1 := by\nproof: (value) => rfl"))))

    pat = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: lean\nkind: value verdict\ntype: rational\nhole-type: ℚ\n"
                        "verdict: big, v=$0 => theorem t : (#q1 : ℚ) + 1 = ?1 := by\nverdict: small, v=$0 => theorem t : (#q1 : ℚ) - 1 = ?1 := by\n"
                        "proof: big, v=$0 => norm_num\nproof: small, v=$0 => norm_num\nrefute: big, v=$0 => norm_num\nrefute: small, v=$0 => norm_num\n---\n  intro v1 h\n  exact h.symm.trans t")
    pf = LN.fill_record_body(pat, "Take 3.", "small, v=2")
    ex, ex_names = LN.exclusivity_part(pat, pf.outcome, pf.surface, pf.signature, pf.match, pf.holes)
    cases.append(("v2.2 pattern outcome: the guess picks the label, its capture is the hole, kind value, `u` built",
                  pf.outcome == "small, v=$0" and pf.signature == "theorem t : (3 : ℚ) - 1 = 2 := by" and LN.outcome_kind(pf.outcome) == "value"
                  and LN.uniqueness_part(pat, pf.outcome, pf.signature, pf.match, pf.holes) is not None))
    cases.append(("v2.2 pattern outcome: another valued outcome is refuted as `¬ ∃ v`, with its hole-type check (B-2)", ex_names == ["rv", "htrv"] and "¬ (∃ (v1 : ℚ), (3 : ℚ) + 1 = v1)" in ex[0]
                  and ex[1] == "theorem htrv : type_of% (fun v1 => (3 : ℚ) + 1 = v1) = (ℚ → Prop) := rfl"))
    mr = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: lean\nkind: value\ntype: set\nread: no solution => set()\nread: x=$0 => {$0}\nhole-type: Set ℤ\n"
                       "signature: theorem t : {x : ℤ | x = #q1} = ?1 := by\nproof: (value) => simp\n---\n  intro v1 h\n  exact h.symm.trans t")
    cases.append(("v2.2 several read lines: a capture-free read is a label read; the capture read serves the rest",
                  LN.derive_holes(mr, "no solution") == ["∅"] and LN.derive_holes(mr, "x=−4") == ["{-4}"] and LN.read_for(mr, "{1, 2}") is None))

    class _RowSampler:
        def __init__(self, rows):
            self.rows = rows

        def draws(self, st, n):
            return self.rows

        def draw(self, st, seed):
            return next(x for x in self.rows if x["seed"] == seed)

    rows = [{"lane": "l", "question": "Compute 3 × 4.", "answer": "12", "seed": 1, "template": "Compute # × #."},
            {"lane": "l", "question": "Find 5 × 6.", "answer": "31", "seed": 2, "template": "Find # × #."},
            {"lane": "l", "question": "Compute 7.", "answer": "7", "seed": 3, "template": "Compute #."}]
    py_lane = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: python\ntype: int\n---\nprint(#q1 * #q2)")
    r, fills = Report(), {}
    lint_block_fills("9.9", py_lane, {"l"}, _RowSampler(rows), 3, r, {}, fills, [])
    cases.append(("v2.2 L84 a draw the block cannot fill fails (seed 3 has one number)", any(rule == "L84" and "(seeds [3])" in m for _, rule, m in r.items)))
    r = Report()
    fill_phase(fills, SimpleNamespace(no_lean=True, jobs=1, no_cache=True), r)
    cases.append(("v2.2 L85 a filled program that prints the wrong answer fails, the right one passes", [m for _, rule, m in r.items if rule == "L85"] and all("[2]" in m for _, rule, m in r.items if rule == "L85")))
    # ---- L98 (Spec 03 §3.5; DESIGN-GUIDE N-1..N-3): a second hash seed, and sorted set displays.
    # Real bodies: 35.1 seed 166 (N-1, str sets), 8.5 `linear_factor_constraint` seed 287 (N-3, table order),
    # the same set through sympy.FiniteSet (sorted), and a hash-ordered list (no display, text differs).
    l98 = {name: LN.parse_lane(Path("unit"), i, f"stage: 9.9\nlane: {name}\ntool: python\ntype: set\n---\nprint(#q1)")
           for i, name in enumerate(("n1", "n3", "listed", "fixed"), 1)}
    fills = {"python": [
        (l98["n1"], "9.9", 166, "L = {'a', 'b', 'd', 'e'}\nR = {'c', 'd'}\nprint((L | R, L & R, L - R))", "x", "set", None, "n1", 0),
        (l98["n3"], "9.9", 287, "print({n for n in range(12) if 4 * (n - 6) % 12 == 0})", "{0, 3, 6, 9}", "set", None, "n3", 0),
        (l98["listed"], "9.9", 5, "print(list({'a', 'b', 'c', 'd', 'e'}))", "x", "set", None, "listed", 0),
        (l98["fixed"], "9.9", 287, "import sympy\nprint(sympy.FiniteSet(*[n for n in range(12) if 4 * (n - 6) % 12 == 0]))", "{0, 3, 6, 9}", "set", None, "fixed", 0)]}
    r = Report()
    fill_phase(fills, SimpleNamespace(no_lean=True, jobs=1, no_cache=True), r)
    l98_at = {name: [m for w, rule, m in r.items if rule == "L98" and w == where(lane.path, lane.line)] for name, lane in l98.items()}
    cases.append(("spec03 L98 fill: N-1 differs across hash seeds and prints unsorted str sets; N-3 prints an int set in table order; "
                  "a hash-ordered list differs with no display; the FiniteSet print passes",
                  any("depends on the hash seed" in m for m in l98_at["n1"]) and any("not in sorted order" in m for m in l98_at["n1"])
                  and len(l98_at["n3"]) == 1 and "'{0, 9, 3, 6}' is not in sorted order" in l98_at["n3"][0]
                  and len(l98_at["listed"]) == 1 and "depends on the hash seed" in l98_at["listed"][0]
                  and l98_at["fixed"] == []))
    rec98 = Record(Path("unit"), 9, {"stage": "35.11", "seed": "188", "tool": "python"}, "", tool="python", body="print(1)", guess="x")
    rec98.typ = "set"
    r = Report()
    lint_python_run(rec98, r, {"runs": [{"rc": 0, "out": "({'d': 1, 'c': 1, 'a': 0}, 'false')\n", "err": ""}] * 2,
                               "hashseed2": {"rc": 0, "out": "({'d': 1, 'a': 0, 'c': 1}, 'false')\n", "err": ""}})
    m98 = [m for _, rule, m in r.items if rule == "L98"]
    cases.append(("spec03 L98 record: the N-2 dict (35.11 seed 188) differs across hash seeds and its keys are unsorted",
                  len(m98) == 2 and "depends on the hash seed" in m98[0] and "dict display" in m98[1]))
    lean_lane = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: lean\nkind: value\ntype: int\nhole-type: ℕ\nsignature: theorem t : #q1 * #q2 = ?1 := by\nproof: (value) => norm_num\n---\n  intro v1 h\n  exact h.symm.trans t")
    r, fills = Report(), {}
    lint_block_fills("9.9", lean_lane, {"l"}, _RowSampler(rows[:2]), 2, r, {}, fills, [])
    run_probes(fills.get("lean", []), SimpleNamespace(no_lean=False, jobs=1, no_cache=True), r)
    l86 = [m for _, rule, m in r.items if rule == "L86"]
    not_run = [m for _, rule, m in r.items if rule == "L51"]
    cases.append(("v2.2 L86 a Lean probe on a draw no exemplar covers is kernel-checked: the wrong one fails, the right one passes",
                  len(fills.get("lean", [])) == 2 and len(l86) == 1 and "seed 2" in l86[0] and not not_run))
    # L92: the `Largest admitted record` line is recomputed from the block's fills
    with tempfile.TemporaryDirectory() as tmpd:
        fam = Path(tmpd) / "fam.md"
        fam.write_text("Largest admitted record of seeds 1-2: seed 1, 5 tokens (v1 form: 9).\n\n```lane\nstage: 9.9\nlane: l\ntool: python\ntype: int\n---\nprint(#q1 * #q2)\n```\n")
        blk = LN.parse_lane(fam, 3, "stage: 9.9\nlane: l\ntool: python\ntype: int\n---\nprint(#q1 * #q2)")
        rs = _RowSampler(rows[:2])
        rs.count = lambda text: len(text)  # a stand-in tokenizer: characters
        r, fills = Report(), {}
        lint_block_fills("9.9", blk, {"l"}, rs, 2, r, {}, fills, [])
        want_tok, want_seed = fills["largest"][(fam.resolve(), 3)][0], min(fills["largest"][(fam.resolve(), 3)][1])[0]
        r = Report()
        big = Record(fam, 12, {"source": "sampler", "seed": str(want_seed), "lane": "l"}, "")
        big.lane = blk
        lint_largest_lines([fam], fills["largest"], 2, r, False, [big])
        stale = [m for _, rule, m in r.items if rule == "L92"]
        n_fix = lint_largest_lines([fam], fills["largest"], 2, Report(), True, [big])
        r = Report()
        lint_largest_lines([fam], fills["largest"], 2, r, False, [big])
        rewritten = fam.read_text().split("\n")[0]
        no_rec = Report()
        lint_largest_lines([fam], fills["largest"], 2, no_rec, False, [])
        other = Record(fam, 12, {"source": "sampler", "seed": "99", "lane": "l"}, "")
        other.lane = blk
        wrong_lane = Report()  # §6.5: the largest seed's record of ANOTHER lane (another generator) does not count
        lint_largest_lines([fam], fills["largest"], 2, wrong_lane, False,
                           [Record(fam, 12, {"source": "sampler", "seed": str(want_seed), "lane": "m"}, "", lane=blk)])
        wrong_rec = Report()
        lint_largest_lines([fam], fills["largest"], 2, wrong_rec, False, [other])
    cases.append(("v2.2 L92 a stale `Largest admitted record` line fails; --rewrite-largest regenerates it and keeps the history in parentheses",
                  len(stale) == 1 and n_fix == 1 and not r.items and want_seed in (1, 2) and want_tok > 5
                  and rewritten == f"Largest admitted record of seeds 1-2: seed {want_seed}, {want_tok} tokens (v1 form: 9)."))
    with tempfile.TemporaryDirectory() as tmpd:
        fam = Path(tmpd) / "tie.md"
        fam.write_text("Largest admitted record of seeds 1-2: seed 1, 40 tokens.\n\n```lane\nstage: 9.9\nlane: l\ntool: python\ntype: int\n---\nprint(#q1 * #q2)\n```\n")
        blk = LN.parse_lane(fam, 3, "stage: 9.9\nlane: l\ntool: python\ntype: int\n---\nprint(#q1 * #q2)")
        rec2 = Record(fam, 12, {"source": "sampler", "seed": "2", "lane": "l"}, "")
        rec2.lane = blk
        tie = {(fam.resolve(), 3): [40, {(1, "l"), (2, "l")}]}
        r_tie = Report()
        lint_largest_lines([fam], tie, 2, r_tie, False, [rec2])
        n_tie = lint_largest_lines([fam], tie, 2, Report(), True, [rec2])
        r_tie2 = Report()
        lint_largest_lines([fam], tie, 2, r_tie2, False, [rec2])
        tie_line = fam.read_text().split("\n")[0]
    cases.append(("v2.2 L92 ties: seeds 1 and 2 both reach the maximum and only seed 2 has a record; `seed 1` is stale and the rewrite names seed 2",
                  [rule for _, rule, _ in r_tie.items] == ["L92"] and n_tie == 1 and not r_tie2.items
                  and tie_line == "Largest admitted record of seeds 1-2: seed 2, 40 tokens."))
    cases.append(("v2.2 L92 m-2: the lane block must hold a sampler record of the largest seed; another seed's record does not count",
                  [rule for _, rule, _ in no_rec.items] == ["L92"] and "no sampler record" in no_rec.items[0][2]
                  and [rule for _, rule, _ in wrong_rec.items] == ["L92"]
                  and [rule for _, rule, _ in wrong_lane.items] == ["L92"] and "no sampler record" in wrong_lane.items[0][2]))
    # SIB-71 (2026-09-27): a value record whose guess fullmatches a pattern
    # label (`$k` captures) is matched against that pattern's `verdict:`
    # templates, not the `signature:` templates. Without that branch in
    # lint_record_lane the in-pattern record fails L32 and this case misses.
    pl = LN.parse_lane(Path("unit"), 1, "stage: 65.9\nlane: l\ntool: lean\nkind: value verdict\ntype: int\nhole-type: ℤ\n"
                       "signature: theorem t : IsLeast {x : ℤ | #q1 ≤ x} ?1 := by\n"
                       "verdict: convex on [$0,inf) => theorem t : {x : ℝ | #q1 * x ≥ 0} = Set.Ici ?(1) := by\n"
                       "proof: (value) => simp\nproof: convex on [$0,inf) => simp\n"
                       "refute: convex on [$0,inf) => simp\nrefute: (value) => simp\n---\n  intro v1 h\n  exact h")
    lanes_p = {("65.9", "l", "lean"): pl}  # v2.4: blocks are keyed (stage, lane, tool)

    def _pattern_rec(guess: str, sig: str) -> Report:
        rec = Record(Path("unit"), 9, {"stage": "65.9", "lane": "l", "tool": "lean", "kind": "value"}, "",
                     question="Where is $3x^3$ convex?", guess=guess, body=f"import Mathlib\n{sig}\n  simp")
        rec.holes = ["0"]
        r_ = Report()
        lint_record_lane(rec, lanes_p, r_, set(), {})
        return r_

    in_pat = _pattern_rec("convex on [0,inf)", "theorem t : {x : ℝ | 3 * x ≥ 0} = Set.Ici 0 := by")
    as_sig = _pattern_rec("convex on [0,inf)", "theorem t : IsLeast {x : ℤ | 3 ≤ x} 0 := by")
    cases.append(("SIB-71 L32: a value record in a pattern outcome matches the pattern's `verdict:` templates, not `signature:`",
                  LN.outcome_of(pl, "convex on [0,inf)") == "convex on [$0,inf)"
                  and not any(rule == "L32" for _, rule, _ in in_pat.items)
                  and any(rule == "L32" for _, rule, _ in as_sig.items)))
    try:
        gen = LN.computed_value("min(k for k in range(64) if 2 ** k > #1)", {"#1": "17"}, [])
    except LN.FillError:
        gen = None
    cases.append(("v2.2 computed slots: a generator expression sees the slots (W-NT, 16.16)", gen == 5))
    cases.append(("v2.2 computed slots: integer constants are exact, `{= -1/2}` is -1/2 (W-OPT)", LN.computed_value("-1/2", {}, []) == Fraction(-1, 2)))
    qa = LN.QuestionAtoms.of("Given S={2,59,73,105,107,115,124}, why can't y0=115 be the maximal element?")
    cases.append(("v2.2 parts run (W-PM F-18): p1..-1 reads the comma groups as parts, q1.. merges them",
                  qa.value("p1..-1") == "2, 59, 73, 105, 107, 115, 124" and qa.value("q1..") != qa.value("p1..")))
    def _compiles(src: str) -> bool:
        try:
            LN.compile_predicate(src)
            return True
        except LN.PredicateError:
            return False
    cases.append(("v2.2 a predicate with an invalid string escape (`'\\d'`) does not compile; the doubled form does (S22 escape rule)",
                  not _compiles(r"search('mod \d+ that', q)") and not _compiles(r"not search('k\|n implies', q)")
                  and _compiles(r"search('mod \\d+ that', q)") and _compiles(r"not search('k\\|n implies', q)")))
    # ---- REVIEW-2 (v2.2): one case per finding routed to the linter
    try:
        LN.compile_predicate("a == 'no' and n[-1] % 4 == 2")
        b1 = False
    except LN.PredicateError as exc:
        b1 = "'a'" in str(exc)
    cases.append(("REVIEW-2 B-1 (mutation 19) a degenerate/exclude predicate that reads the answer does not compile", b1))
    cases.append(("REVIEW-2 B-3 a (mutation 23) hypotheses named `_` need a witness",
                  needs_witness("theorem t (x : ℤ) (_ : x < 0) (_ : 0 < x) : ¬ Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 99 0 := by")))
    cases.append(("REVIEW-2 B-3 b (mutation 22) two defining equations of one binder need a witness; one does not",
                  needs_witness("theorem t (x : ℤ) (h1 : x = 99 * 1) (h2 : x = 0 * 1) : x ≠ 1 := by")
                  and not needs_witness("theorem t (x : ℤ) (h1 : x = 99 * 1) : x ≠ 1 := by")))
    data_, hyps_ = LN.binder_groups("(p : ℕ) (hp : Nat.Prime p) (f : ℝ → ℝ) (P : EuclideanSpace ℝ (Fin 2)) (G : SimpleGraph (Fin p))")
    cases.append(("REVIEW-2 B-3 a binders are classed by their type, not their name: a predicate type is a hypothesis",
                  hyps_ == [("hp", "Nat.Prime p")] and data_ == ["(p : ℕ)", "(f : ℝ → ℝ)", "(P : EuclideanSpace ℝ (Fin 2))", "(G : SimpleGraph (Fin p))"]))
    fl = LN.parse_lane(Path("unit"), 1, "stage: 16.14\nlane: l\ntool: lean\nkind: value verdict\ntype: tuple\nhole-type: ℕ × ℕ\n"
                       "signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #q1 * y ^ 2 + 1} ?1 := by\n"
                       "verdict: no solution => theorem t : False := by\nproof: (value) => norm_num\nproof: no solution => simp\n"
                       "refute: no solution => exact id\nrefute: (value) => simp\n---\n  intro v1 h\n  exact h.unique t")
    r = Report()
    lint_lane_block(fl, r)
    cases.append(("REVIEW-2 B-3 c (mutation 24) a verdict statement with no question slot (`False`) fails L89", any(rule == "L89" and "no solution" in m for _, rule, m in r.items)))
    rd = LN.parse_lane(Path("unit"), 1, "stage: 24.10\nlane: l\ntool: python\ntype: record\nread: 3+$0+x+$1 => $0\n---\nprint(#q1)")
    r = Report()
    lint_lane_block(rd, r)
    cases.append(("REVIEW-2 B-4 a `read:` capture the template drops fails L88", any(rule == "L88" and "$1" in m for _, rule, m in r.items)))
    wk = LN.parse_lane(Path("unit"), 1, "stage: 13.1\nlane: l\ntool: lean\nkind: value\ntype: int\nhole-type: ℕ\n"
                       "signature: theorem t : (#q2 + 5 : ℝ) / 6 + 0 < ?1 ∧ (?1 : ℝ) ≤ (#q2 + 11) / 6 := by\nproof: (value) => norm_num\n---\n  intro v1 h\n  omega")
    wf = LN.fill_record_body(wk, "For $x>0$, find the minimum of $x + 121/x$.", "22")
    u_text = LN.uniqueness_part(wk, wf.outcome, wf.signature, wf.match, wf.holes)
    ht_line = "theorem ht : type_of% (fun v1 => (121 + 5 : ℝ) / 6 + 0 < v1 ∧ (v1 : ℝ) ≤ (121 + 11) / 6) = (ℕ → Prop) := rfl"
    ht_body = "import Mathlib\n" + ht_line + "\ntheorem ht2 : type_of% (fun v1 => (121 + 5 : ℝ) / 6 + 0 < v1) = (ℝ → Prop) := rfl"
    ht_res = run_lean(ht_body)
    cases.append(("REVIEW-2 B-2 (mutation 21) `u` comes with `ht`: a hole the statement elaborates at ℝ under `hole-type: ℕ` fails in Lean, a matching type passes",
                  u_text is not None and ht_line in u_text and lean_ran(ht_res)[0]
                  and not theorem_ok(ht_res, ht_body, "ht")[0] and theorem_ok(ht_res, ht_body, "ht2")[0]))
    dead_body = "import Mathlib\ntheorem t : ∃ x : ℝ, 0 < x ∧ x + 121 / x ≤ 121 := by\n  have h1 : (22 : ℝ) ≤ 22 := le_refl _\n  exact ⟨11, by norm_num, by norm_num⟩"
    live_body = "import Mathlib\ntheorem t : 12 ∣ 84 := by\n  obtain ⟨m, h2⟩ : ∃ m : ℕ, 84 = 12 * m := ⟨7, by norm_num⟩\n  exact ⟨m, h2⟩"
    dead_abl, live_abl = claim_ablations(dead_body, "22"), claim_ablations(live_body, "7")
    dres = run_lean(dead_abl[0][1]) if len(dead_abl) == 1 else {}
    lres = run_lean(live_abl[0][1]) if len(live_abl) == 1 else {}
    cases.append(("REVIEW-2 M-10 (mutation 25) a claim `have` the proof does not need still checks when ablated (L58); a needed typed obtain does not",
                  lean_ran(dres)[0] and lean_verdict(dres)[0] and lean_ran(lres)[0] and not lean_verdict(lres)[0]))
    with tempfile.TemporaryDirectory() as tmpd:
        c = Cache(Path(tmpd) / "c", "unit-env")
        bad = {"rc": 1, "out": "/tmp/x.lean:2:0: error: unsolved goals", "lean_ms": 5}
        c.put("lean", "BODY", bad)
        f = next((Path(tmpd) / "c").glob("lean-*.json"))
        entry = json.loads(f.read_text())
        entry["value"]["rc"] = 0
        f.write_text(json.dumps(entry))
        forged = Cache(Path(tmpd) / "c", "unit-env")
        miss = forged.get("lean", "BODY")
        mode = (Path(tmpd) / "c").stat().st_mode & 0o777
    cases.append(("REVIEW-2 M-11 (mutation 26) a cache entry edited to rc 0 fails its MAC and is re-run; the cache directory is mode 0700",
                  miss is None and forged.forged == 1 and mode == 0o700))
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.generators.registry import GeneratorRegistry

    reg = Sampler.__new__(Sampler)
    reg.registry, reg._cache = GeneratorRegistry, {}
    la = [TRACES / "band-32-linear-algebra" / n for n in ("linear-algebra-1.md", "linear-algebra-1-rank.md", "linear-algebra-1-decision-lanes.md")]
    parts: dict = {}
    for path in la:
        for b in fenced_blocks(path):
            if b.info == "coverage":
                cov = parse_coverage(b, Report())
                sts = [st for st in cov["stages"] if st != "32.12"]  # the mutation: 32.12 dropped
                for st in sts:
                    u = reg.stage_unit(st)
                    parts.setdefault(u, {}).setdefault(where(path, b.line), []).append(st)
    unit_parts = {u: [(sts, w) for w, sts in ws.items()] for u, ws in parts.items()}
    fails77 = unit_partition_findings(unit_parts, reg, True, Report(), declared={})
    cases.append(("REVIEW-2 M-8 (mutation 20) a band-32 run with 32.12 dropped fails L77 though the files declare `stages:` and no `module:`",
                  any("32.12" in m for _, m in fails77)))
    recs = [Record(Path("unit-a"), 1, {"tool": "python"}, "", body="print(1 // 0)", guess="1"),
            Record(Path("unit-b"), 1, {"tool": "python"}, "", body="print(2 // 0)", guess="1")]
    r = Report()
    r.fail(where(recs[0].path, 1), "L22", "import os (the static failure)")
    run_python_records(recs, r, Cache(None, None))
    ran_a = any(w == where(recs[0].path, 1) and rule in {"L34", "L35", "L36"} for w, rule, _ in r.items)
    ran_b = any(w == where(recs[1].path, 1) and rule == "L34" for w, rule, _ in r.items)
    cases.append(("REVIEW-2 M-5 (mutation 15) a body that failed a static rule is never run; a clean body runs in the sandbox", not ran_a and ran_b))
    # ---- R-9 (S3-DEC): `decimal` in the import table, `.normalize()` allowed, `.quantize()` banned, type decimal
    def _static(body):
        r_ = Report()
        lint_python_static(Record(Path("unit-dec"), 1, {"tool": "python"}, "", body=body, guess="13"), r_)
        return {rule for _, rule, _ in r_.items}
    cases.append(("R-9 L22/L25 a Decimal program with `.normalize()` passes the static rules",
                  not _static("from decimal import Decimal\nprint((Decimal('7.8') + Decimal('5.2')).normalize())")))
    cases.append(("R-9 L22 a Decimal program without its import line fails",
                  "L22" in _static("print(Decimal('2.8') * Decimal('2.42'))")))
    cases.append(("R-9 L22 the import lines are sorted by module (decimal before fractions)",
                  "L22" in _static("from fractions import Fraction\nfrom decimal import Decimal\n"
                                   "x = Fraction('7.8') + Fraction('5.2')\nprint(Decimal(x.numerator) / x.denominator)")
                  and not _static("from decimal import Decimal\nfrom fractions import Fraction\n"
                                  "x = Fraction('7.8') + Fraction('5.2')\nprint(Decimal(x.numerator) / x.denominator)")))
    cases.append(("R-9 L25 `.quantize()` rounds and stays banned",
                  "L25" in _static("from decimal import Decimal\nprint(Decimal('2.555').quantize(Decimal('0.01')))")))
    cases.append(("R-9 L67 `decimal` is a Python answer type", "decimal" in PY_TYPES))

    def _typing(text):
        r_ = Report()
        lint_lane_typing(LN.parse_lane(Path("unit-dec"), 1, text), "unit-dec:1", r_)
        return [m for _, rule, m in r_.items if rule == "L67"]
    cases.append(("R-9 L67 an op lane may state its op's type (STYLE §8.5), and needs none; two plain types still fail",
                  not _typing("stage: 4.4.1\nlane: l\ntool: python\ntype: decimal\nop: decimal_value(m1)\n")
                  and not _typing("stage: 4.4.1\nlane: l\ntool: python\nop: decimal_value(m1)\n")
                  and bool(_typing("stage: 4.4.1\nlane: l\ntool: python\ntype: decimal\ntype: rational\nop: decimal_value(m1)\n"))))
    # ---- v2.3 (LET, bands 2-6 build): letter slots `%k` bound to `vN`, L93, type lexpr
    cases.append(("v2.3 letters: question order, repeats kept, Greek, a function name, juxtaposed letters; not π, a LaTeX command, prose or a subscript digit",
                  LN.question_letters("Solve $kν + H = e$ for $k$?") == ["k", "ν", "H", "e", "k"]
                  and LN.question_letters("Find all x in $G(x) = 5/(x + 99)$") == ["G", "x", "x"]
                  and LN.question_letters("$l = πk²$, $k = 1, π = 3.14$ and $a_1 \\times \\text{area} + b$") == ["l", "k", "k", "a", "b"]))
    cases.append(("v2.3 L82 a letter slot takes vN only, and vN fills no other slot",
                  bind_error("%1=q1") and bind_error("#1=v1") and bind_error("@1=v1") and bind_error("%1=v0")
                  and not bind_error("search('for', q) => %1=v1 %2=v4 #1=s1 @1=o1")))
    let_lane = LN.parse_lane(Path("unit"), 1, "stage: 9.9\nlane: l\ntool: python\ntype: lexpr\nbind: %1=v1 %2=v2 %3=v3 %4=v4 @1=o1\n---\n"
                             "import sympy\n%1, %2, %3 = sympy.symbols('%1 %2 %3')\nprint(sympy.solve(sympy.Eq(%1 @1 %2, %3), %4)[0])")
    try:
        greek_body = LN.fill_record_body(let_lane, "Solve $λ − I = ω$ for $λ$?", "ω + I").body
    except LN.FillError as exc:  # a broken letter reader must fail this case, not crash the self-test
        greek_body = f"FillError: {exc}"
    cases.append(("v2.3 the fill names each symbol by the question's letter, Greek included",
                  greek_body == "import sympy\nλ, I, ω = sympy.symbols('λ I ω')\nprint(sympy.solve(sympy.Eq(λ - I, ω), λ)[0])"))
    try:
        LN.fill_record_body(let_lane, "Solve $r + i = G$?", "G − i")
        short = None
    except LN.FillError as exc:
        short = exc
    cases.append(("v2.3 a letter slot bound past the question's letters is a fill error, never a default",
                  short is not None and short.code == "fill_error" and "3 letter(s)" in short.detail))
    def refused(letter, tool):
        try:
            LN.letter_name_check(letter, tool, "unit")
            return False
        except LN.FillError:
            return True
    cases.append(("v2.3 a Lean fill refuses λ (Lean syntax), Python keeps it; a non-NFKC-stable letter (µ U+00B5) is refused",
                  refused("λ", "lean") and not refused("λ", "python") and refused("\u00b5", "python") and not refused("μ", "python")))
    tmpl = LN.python_templates(let_lane.body)[0]
    good = "import sympy\nr, i, G = sympy.symbols('r i G')\nprint(sympy.solve(sympy.Eq(r + i, G), r)[0])"
    cases.append(("v2.3 L93 a program that names a letter the question does not write fails; the question's own letters pass",
                  not LN.symbol_name_problems(good, "Solve $r + i = G$ for $r$?", tmpl)
                  and bool(LN.symbol_name_problems(good.replace("r", "x"), "Solve $r + i = G$ for $r$?", tmpl))))
    fixed_in_letter_lane = "import sympy\n%1, x = sympy.symbols('%1 x')\nprint(%1 + x)"
    cases.append(("v2.3 L93 a fixed name in a lane with letter slots fails; a lane-fixed name in a template without one passes (8.6 `t`); a letter declared twice fails",
                  bool(LN.symbol_name_problems("import sympy\nr, x = sympy.symbols('r x')\nprint(r + x)", "Take $r + x$.", fixed_in_letter_lane))
                  and not LN.symbol_name_problems("import sympy\nt = sympy.symbols('t')\nprint(t)", "Solve $8x+9y=3$.", "import sympy\nt = sympy.symbols('t')\nprint(t)")
                  and bool(LN.symbol_name_problems("import sympy\nr, r = sympy.symbols('r r')\nprint(r)", "Take $r + r$.", "import sympy\n%1, %2 = sympy.symbols('%1 %2')\nprint(%1)"))))
    rec93 = Record(Path("unit"), 1, {"stage": "9.9", "lane": "l", "tool": "python", "kind": "value"}, "",
                   question="Solve $r + i = G$ for $r$?", body=good.replace("G", "W"), guess="G − i", qtext="Solve $r + i = G$ for $r$?")
    r = Report()
    lint_record_lane(rec93, {("9.9", "l", "python"): let_lane}, r, set(), {})
    cases.append(("v2.3 L93 on a record: a symbol the question does not write (W for G) fails the record",
                  any(rule == "L93" and "'W'" in m for _, rule, m in r.items)))
    from olympiad_data.tool_records import comparator as CMP
    cases.append(("v2.3 lexpr: juxtaposed letters multiply (kl = k*l, not k*m), Greek after a digit, E and I are letters, an equation compares side by side",
                  CMP.same(CMP.read_guess("kl", "lexpr", None), CMP.read_stdout("k*l", "lexpr"), "lexpr")
                  and not CMP.same(CMP.read_guess("kl", "lexpr", None), CMP.read_stdout("k*m", "lexpr"), "lexpr")
                  and CMP.same(CMP.read_guess("(λ + V)q − 3ν", "lexpr", None), CMP.read_stdout("q*(V + λ) - 3*ν", "lexpr"), "lexpr")
                  and CMP.read_guess("E/I", "lexpr", None) == _sympy().Symbol("E") / _sympy().Symbol("I")
                  and CMP.same(CMP.read_guess("μ = −1/4e", "lexpr", None), CMP.read_stdout("Eq(μ, -e/4)", "lexpr"), "lexpr")
                  and not CMP.same(CMP.read_guess("μ = −1/4e", "lexpr", None), CMP.read_stdout("Eq(-e/4, μ)", "lexpr"), "lexpr")))
    cases += op_lane_cases()
    cases += t405_cases()
    cases += w_sm_cases()
    ok = True
    for name, good in cases:
        ok &= good
        print(f"{'CAUGHT' if good else 'MISSED'} unit: {name}")
    return ok


def w_sm_cases() -> list:
    """maintainer rulings 2026-10-05 (W-SM): the search loop of an op lane (L23, STYLE §4.3) and the print of the
    numerals of type `decimals` (L24, STYLE §4.4). Each rule has the case it allows and a near miss it refuses."""
    cases = []
    # W-READ: a prose expression's letter (`eN`) is lane-fixed for a record of an op lane that references it; a
    # letter the prose does not write, or one of an `eN` no op line references, still fails L93
    prose_lane = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: l\ntool: python\nop: derivative(e1)\n---")
    pq = "Compute p′(x) by the power rule. Data: p(x)=3x^2 - x."
    pbody = "import sympy\nx = sympy.symbols('x')\nprint(sympy.diff(3 * x ** 2 - x, x))"
    unref = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: l\ntool: python\nop: expand(m1)\n---")
    cases.append(("W-READ L93 an op lane's prose letter (`eN`) is lane-fixed; another letter, or an unreferenced `eN`, is not",
                  not LN.symbol_name_problems(pbody, pq, OC.record_fixed_template(prose_lane, pq, pbody))
                  and bool(LN.symbol_name_problems(pbody.replace("x", "t"), pq, OC.record_fixed_template(prose_lane, pq, pbody.replace("x", "t"))))
                  and bool(LN.symbol_name_problems(pbody, pq, OC.record_fixed_template(unref, pq, pbody)))))
    op = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: l\ntool: python\ntype: record\nop: graph_degrees_connected(d1, d2)\n---")
    raw = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: l\ntool: python\ntype: record\n---\nprint(1)")
    bfs = ("V = {'a', 'b'}\nE = {('a', 'b')}\nseen = set()\nlevel = {min(V)}\nwhile level:\n    seen |= level\n"
           "    level = {w for u, w in E if u in level} - seen\nprint((len(E), seen == V))")

    def rules(body, lane, typ="record"):
        rec = Record(Path("unit"), 1, {"stage": "9.9", "lane": "l", "tool": "python", "kind": "value"}, "",
                     question="Data: V=[a,b], E=[(a,b)].", body=body)
        rec.typ = typ
        r = Report()
        lint_python_static(rec, r, lane)
        return [(rule, m) for _, rule, m in r.items if rule in {"L23", "L24", "L29"}]

    cases.append(("W-SM L23 an op lane's BFS loop in the declared form passes", rules(bfs, op) == []))
    cases.append(("W-SM L23 the same loop in a template lane fails (straight-line programs only)",
                  any(rule == "L23" and "only in an op lane" in m for rule, m in rules(bfs, raw))))
    two = bfs.replace("print(", "while level:\n    level = set()\nprint(")
    cases.append(("W-SM L23 a second loop fails", any(rule == "L23" and "more than one" in m for rule, m in rules(two, op))))
    branch = bfs.replace("    seen |= level\n", "    if level:\n        seen |= level\n")
    cases.append(("W-SM L23 a branch inside the loop fails", any(rule == "L23" for rule, _ in rules(branch, op))))
    fresh = bfs.replace("    seen |= level\n", "    new = level\n")
    cases.append(("W-SM L23 a loop that binds a name not bound before it fails",
                  any(rule == "L23" and "not state bound before the loop" in m for rule, m in rules(fresh, op))))
    pair = "from decimal import Decimal\nprint(Decimal('612.7') - Decimal('27.4'), Decimal('612.7') + Decimal('27.4'))"
    cases.append(("W-SM L24 type decimals prints two numerals as two arguments", rules(pair, raw, "decimals") == []))
    cases.append(("W-SM L24 two print arguments under any other type fail",
                  any(rule == "L24" and "decimals" in m for rule, m in rules(pair, raw, "set"))))
    cases.append(("W-SM L24 `sep=` fails under type decimals",
                  any(rule == "L24" and "no keywords" in m for rule, m in rules(pair.replace("))", "), sep=', ')"), raw, "decimals"))))
    cases.append(("W-SM L29 two constant arguments are a stated answer",
                  any(rule == "L29" for rule, _ in rules("print(585.3, 640.1)", raw, "decimals"))))
    return cases


def trained_count(question: str, tool: str, body: str, response: str) -> int:
    """Spec 03 T-210: the token count of a Python record in its trained form
    (the §3.1 render of question, tool, body and response; the SmolLM2 run's
    tokenizer, `tool_records.trained_form`), the count admission writes as
    `trained_tokens`. L17, L91 and L92 count the stored tag form
    (`Sampler.count`) until a band migrates (Phase 6); a migrated band's checks
    count with this function, the response being the L85 run's stdout."""
    from olympiad_data.tool_records import trained_form as TF

    return TF.trained_counts([(question, tool, body, response)])[0]


def t405_cases() -> list:
    """Spec 03 T-405 (lean-recipes.md §5) and the T-210 token helper, on
    constructed inputs."""
    from olympiad_data.tool_records.ops import lean as LEAN

    cases = []
    # L-1: a guess number keeps its thousands comma; Lean writes it without
    dead = ("import Mathlib\ntheorem t : ∃ x : ℝ, 0 < x ∧ x + 1 / x ≤ 2 := by\n"
            "  have h1 : (1000 : ℝ) ≤ 1000 := le_refl _\n  exact ⟨1, by norm_num, by norm_num⟩")
    cases.append(("T-405 L-1 a claim fact stating the comma guess `1,000` is ablated (it was never ablation-tested)",
                  [ln for ln, _ in claim_ablations(dead, "1,000")] == [3] and [ln for ln, _ in claim_ablations(dead, "1000")] == [3]))
    # L-2: `=`/`≠` and `∈`/`∉` are negation pairs only when the relation is the principal connective
    sig = lambda st: f"theorem t : {st} := by"  # noqa: E731
    yes = [("#1 = #2", "#1 ≠ #2"), ("#1 ∉ S", "#1 ∈ S"), ("f (#1 = 1) = #2", "f (#1 = 1) ≠ #2")]
    no = [("∀ x : ℕ, x * #1 = 0", "∀ x : ℕ, x * #1 ≠ 0"), ("#1 = #2 ∧ #3 = 4", "#1 ≠ #2 ∧ #3 = 4"),
          ("#1 = #2", "#1 ≠ #3"), ("#1 = #2", "#1 ∉ #2"), ("∑ i ∈ S, i = #1", "∑ i ∈ S, i ≠ #1")]
    cases.append(("T-405 L-2 `a = b`/`a ≠ b` and `a ∈ s`/`a ∉ s` are negation pairs; a binder, a second relation or another change is not",
                  all(negation_pair(sig(a), sig(b)) for a, b in yes) and not any(negation_pair(sig(a), sig(b)) for a, b in no)
                  and not negation_pair("theorem t (x : ℕ) : x = #1 := by", "theorem t (y : ℕ) : x ≠ #1 := by")))
    ne_lane = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: l\ntool: lean\nkind: verdict\nbind: #1=q1 #2=q2\n"
                            "verdict: equal => theorem t : (#1 : ℕ) = #2 := by\nverdict: different => theorem t : (#1 : ℕ) ≠ #2 := by\n"
                            "proof: equal => rfl\nproof: different => decide\n---")
    try:
        ne_parts = LN.exclusivity_part(ne_lane, "different", 0, "theorem t : (3 : ℕ) ≠ 4 := by", LN.Match({"#1": "3", "#2": "4"}, [], {}), [])
    except LN.FillError as exc:
        ne_parts = str(exc)
    cases.append(("T-405 L-2 a `=`/`≠` verdict lane needs no `refute:` line (before L-2: no_refutation)", ne_parts == ([], [])))
    # L-3: a Lean op-lane record is routed to the builder statements, never skipped
    op_lane = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: l\ntool: lean\nop: crt(n1)\n---")
    rec = Record(Path("unit.md"), 2, {"stage": "9.9", "lane": "l", "seed": "1", "tool": "lean", "kind": "verdict", "source": "sampler"}, "")
    rec.body, rec.question, rec.guess, rec.key, rec.lane = "import Mathlib\ntheorem t : (3 : ℕ) ≠ 4 := by\n  decide", "$3$ and $4$", "different", "9.9/1/sampler", op_lane
    r = Report()
    lean_phase([rec], [], SimpleNamespace(no_lean=True, no_cache=True, jobs=1), r)
    cases.append(("T-405 L-3 a Lean op-lane record whose op is not a Lean op (`crt` is not in LEAN_OPS) fails L56 instead of skipping u, the refutations and w",
                  any(rule == "L56" and "Lean op-lane" in m and "unknown_op" in m for _, rule, m in r.items)))
    b = LEAN.Binders().data("n", "ℤ").hyp(LEAN.binop(LEAN.term("7"), "∣", LEAN.ident("n")))
    claim = LEAN.claim(LEAN.binop(LEAN.term("49"), "∣", LEAN.binop(LEAN.ident("n"), "^", LEAN.term("2"))), b)
    w_text, w_names = EM.lean_op_theorems(EM.LeanOp(claim, witness=("exact ⟨0, dvd_zero 7⟩",)))
    same = LEAN.verdict(LEAN.binop(LEAN.term("3"), "∣", LEAN.term("12")), True)
    other = LEAN.verdict(LEAN.binop(LEAN.term("5"), "∣", LEAN.term("12")), True)
    r_text, r_names = EM.lean_op_theorems(EM.LeanOp(same, {"five": other}, {"five": ("decide",)}))
    cases.append(("T-405 L-3 the op-lane set comes from the builders: a claim with a hypothesis gets `w` (Statement.witness), another verdict `r1` (lean.exclusivity)",
                  w_names == ("t", "w") and w_text == "theorem w : ∃ (n : ℤ), (7 ∣ n) := by\n  exact ⟨0, dvd_zero 7⟩"
                  and r_names == ("t", "r1") and r_text == "theorem r1 : ¬ (5 ∣ 12) := by\n  decide"))
    # T-210: the trained form's count (§3.1 render, SmolLM2 think_boxed tokenizer) is not the stored form's
    q, body = "Work out $18 + 82$? Solve it in Python.", "print(18 + 82)"
    cases.append(("T-210 the trained-form count of a pinned record is 67 SmolLM2 tokens",
                  trained_count(q, "python", body, "100") == 67))
    return cases


def op_lane_cases() -> list:
    """Spec 03 (STYLE §8.5): L99 op-lane checks, the same L84/L85 on op
    output, and the L100 raw-lane counter, on constructed lanes and draws."""
    cases = []

    def lane_of(*lines):
        return LN.parse_lane(Path("unit.md"), 1, "\n".join(("stage: 9.9", "lane: l", "tool: python") + lines) + "\n---")

    def rules(lane):
        r = Report()
        lint_lane_block(lane, r)
        return r

    def has(r, rule, text=""):
        return any(ru == rule and text in m for _, ru, m in r.items)

    cases.append(("spec03 L99 a literal in an op line is refused", has(rules(lane_of("op: expand(3)")), "L99", "literal 3 is refused")))
    cases.append(("spec03 L99 an unknown op", has(rules(lane_of("op: expnad(m1)")), "L99", "no op named 'expnad'")))
    cases.append(("spec03 L99 a reference kind that never fills its parameter (v1 for an Eq)",
                  has(rules(lane_of("op: solve_for(v1, m1)")), "L99", "takes Eq, got Symbol")))
    cases.append(("spec03 L99 a wrong number of arguments", has(rules(lane_of("op: solve_for(m1)")), "L99", "takes 2 argument(s), got 1")))
    clean = rules(lane_of("op: solve_for(m1, v1)"))
    cases.append(("spec03 a well-formed op lane without `type:` or a body passes the block rules", not clean.items))

    class _Sampler:
        count = None

        def __init__(self, q, a):
            self.q, self.a = q, a

        def draws(self, st, n):
            return [{"lane": "l", "seed": 1, "question": self.q, "answer": self.a, "template": self.q}]

    def fill(lane, q, a):
        r, fills = Report(), {}
        lint_block_fills("9.9", lane, {"l"}, _Sampler(q, a), 1, r, {}, fills, [])
        return r, fills

    r, _ = fill(lane_of("op: expand(m2)"), "Expand $(x + 1)(x + 2)$.", "x^2 + 3x + 2")
    cases.append(("spec03 L99 an unresolved reference on a draw (m2 of a one-span question)", has(r, "L99", "unresolved_reference")))
    r, _ = fill(lane_of("op: expand(m1)"), "Solve $3x + 7 = 22$.", "5")
    cases.append(("spec03 L99 a type mismatch on a draw (an Eq span for expand)", has(r, "L99", "op_arg_type")))
    r, fills = fill(lane_of("op: expand(m1)"), "Expand $(x + 1)(x + 2)$.", "x^2 + 3x + 2")
    ok_fill = not r.items and len(fills.get("python", [])) == 1
    cases.append((f"spec03 L84 an op lane fills a clean draw {r.items[:2]}", ok_fill))
    r_wrong, fills_wrong = fill(lane_of("op: expand(m1)"), "Expand $(x + 1)(x + 2)$.", "x^2 + 3x + 3")
    r85, r85w = Report(), Report()
    fill_phase(fills, SimpleNamespace(no_lean=True), r85)
    fill_phase(fills_wrong, SimpleNamespace(no_lean=True), r85w)
    cases.append(("spec03 L85 runs on op output: the compiled program prints the DSL answer, and a wrong DSL answer fails L85",
                  ok_fill and not r85.items and has(r85w, "L85", "not the DSL answer")))
    r, fills = fill(lane_of("op: solve_for(m1, v1)"), "Solve $3x − 12 = 0$ for $x$.", "4")
    cases.append(("spec03 L84 both solve_for variants are filled on every draw", not r.items and len(fills.get("python", [])) == 2))

    def roots(e, v):  # a probe emitter whose program never writes the question's `= 0`
        return OC.R.Prog((), f"sympy.solve({e.sides[0]}, {v.py})", consumed=("0",) if e.rhs_is_zero else ())

    OC.R.register(lambda: OC.R.Op("probe_roots", (("e", OC.R.T("Eq")), ("v", OC.R.T("Symbol"))), OC.R.T("List[Expr]"),
                                  (OC.R.Emitter("list", roots),), "expr", "a self-test probe; asked by `probe`", ("probe",)))
    try:
        r, fills = fill(lane_of("op: probe_roots(m1, v1)"), "Solve $3x − 12 = 0$ for $x$.", "[4]")
    finally:
        OC.R.unregister("probe_roots")
    cases.append(("spec03 L84 a number the emitter consumes (`= 0` of `sympy.solve(lhs, x)`) is no L30 miss",
                  not r.items and len(fills.get("python", [])) == 1))

    ledger = {("9.9", "raw_a"): 9, ("9.9", "op_b"): 9, ("9.9", "gone"): 9}
    raw_a = LN.parse_lane(Path("unit.md"), 1, "stage: 9.9\nlane: raw_a\ntool: python\ntype: int\n---\nprint(1 + 2)")
    raw_new = LN.parse_lane(Path("unit.md"), 2, "stage: 9.9\nlane: raw_new\ntool: python\ntype: int\n---\nprint(1 + 2)")
    op_b = LN.parse_lane(Path("unit.md"), 3, "stage: 9.9\nlane: op_b\ntool: python\nop: expand(m1)\n---")
    fails, counts = raw_lane_findings([raw_a, raw_new, op_b], ledger, full_run=False)
    msgs = [m for _, m in fails]
    cases.append(("spec03 L100 a new raw lane fails, an op lane still in raw-lanes.tsv fails, a listed raw lane passes",
                  any("raw_new is a new raw-template lane" in m for m in msgs) and any("op_b is an op lane" in m for m in msgs)
                  and not any("raw_a" in m for m in msgs) and counts == {9: (2, 3)}))
    fails, _ = raw_lane_findings([raw_a], ledger, full_run=True)
    cases.append(("spec03 L100 in a full run a ledger row with no Python lane block is stale",
                  any("row 9.9 gone" in m for _, m in fails) and not any("raw_a" in m for _, m in fails)))
    real = read_raw_ledger()
    rows = sum(1 for ln in RAW_LANES.read_text().splitlines() if re.match(r"\d+\t", ln))  # the count only goes down (§3.7): never a fixed floor
    # every data row reads back as (stage, lane) -> band; no pinned row, since a migration removes rows (W-23 removed 2.3)
    data = [ln.split("\t") for ln in RAW_LANES.read_text().splitlines() if re.match(r"\d+\t", ln)]
    cases.append(("spec03 L100 the real ledger reads (band, stage, lane rows)", rows > 0 and len(real) == rows
                  and all(real.get((c[1], c[2])) == int(c[0]) for c in data)))
    with tempfile.TemporaryDirectory() as tmp:
        fam = Path(tmp) / "probe.md"
        fam.write_text("# Trace family: probe\n\nOp lanes: migrated\n\n```lane\nx\n```\n")
        raw = LN.parse_lane(fam, 5, "stage: 9.9\nlane: l\ntool: python\ntype: int\n---\nprint(1 + 2)")
        why = LN.parse_lane(fam, 5, "stage: 9.9\nlane: l\ntool: python\ntype: int\nwhy-raw: no op for a sum of two literals\n---\nprint(1 + 2)")
        cases.append(("spec03 L100 a raw lane in a migrated family file needs `why-raw:`",
                      has(rules(raw), "L100", "why-raw") and not has(rules(why), "L100")))
    return cases


if __name__ == "__main__":
    sys.exit(main())
