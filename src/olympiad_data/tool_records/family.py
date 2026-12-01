"""Read the trace family files and STYLE.md (the tool-record contract).

A family file (`docs/specs/02-track-b-curriculum-and-rl/traces/band-*/*.md`)
holds fenced blocks: ```lane (the per-lane contract, STYLE.md §8.4),
```record (hand-checked exemplars, §8.1), ```coverage (the lane status table,
§8.3). This module parses them with
the same rules as `scripts/trace_design/lint_records.py` (fences, headers,
record bytes) and exposes them to the emitter. It reads; it never writes.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from olympiad_data.tool_records import lane_spec as LS

REPO = Path(__file__).resolve().parents[3]
TRACES = REPO / "docs/specs/02-track-b-curriculum-and-rl/traces"
STYLE = TRACES / "STYLE.md"
EOS = "<|endoftext|>"

FENCE = re.compile(r"^(`{3,})(.*)$")
RECORD_RE = re.compile(
    r"\A(?P<q>.+?)\n<\|tool\|>(?P<tool>[a-z]+)\n(?P<body>.*)\n<\|/tool\|>\n<\|A\|>(?P<guess>.*)<\|/A\|>"
    + re.escape(EOS) + r"\Z",
    re.S,
)


class FamilyError(Exception):
    """A family file or STYLE.md that does not parse. Never swallowed."""


@dataclass
class Block:
    path: Path
    line: int  # 1-based line of the opening fence
    info: str
    text: str


@dataclass
class Exemplar:
    """One ```record block: its header and the record bytes."""

    path: Path
    line: int
    header: dict
    raw: str
    question: str
    tool: str
    body: str
    guess: str

    @property
    def stage(self) -> str:
        return self.header["stage"]

    @property
    def lane(self) -> str:
        return self.header["lane"]

    @property
    def seed(self) -> int:
        return int(self.header["seed"])

    @property
    def source(self) -> str:
        return self.header["source"]


@dataclass
class CoverageRow:
    stage: str
    lane: str
    tool: str
    status: str
    note: str
    path: Path


@dataclass
class Family:
    """Everything the emitter reads from the family files.

    v2.4 (K2): one (stage, lane) of a substage of bands 15, 16, 20, 23, 31, 35 may have
    a Lean and a Python lane block (a dual lane) and a coverage row per tool.
    `blocks` and `coverage_rows` hold every block and row by tool; `lanes` and
    `coverage` are the views of the lanes that have exactly one, so a consumer
    that does not know about dual lanes finds no block for one, rather than
    silently one of the two."""

    blocks: dict = field(default_factory=dict)  # (stage, lane) -> {tool: LS.Lane}
    exemplars: list = field(default_factory=list)  # [Exemplar]
    coverage_rows: dict = field(default_factory=dict)  # (stage, lane) -> {tool: CoverageRow}
    files: list = field(default_factory=list)

    @property
    def lanes(self) -> dict:
        """(stage, lane) -> LS.Lane for every lane with one lane block."""
        return {k: next(iter(v.values())) for k, v in self.blocks.items() if len(v) == 1}

    @property
    def coverage(self) -> dict:
        """(stage, lane) -> CoverageRow for every lane with one coverage row."""
        return {k: next(iter(v.values())) for k, v in self.coverage_rows.items() if len(v) == 1}

    def is_dual(self, stage: str, lane: str) -> bool:
        """A lane with a Lean and a Python block: its draw key picks the tool (v2.4, K2)."""
        return len(self.blocks.get((stage, lane), {})) == 2

    def exemplars_of(self, stage: str, lane: str, source: str = "sampler") -> list:
        return [e for e in self.exemplars if e.stage == stage and e.lane == lane and e.source == source]


def fenced_blocks(path: Path) -> list:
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
            raise FamilyError(f"{path}:{start + 1}: unclosed fence")
        blocks.append(Block(path, start + 1, info, "\n".join(body)))
        i += 1
    return blocks


def split_header(block: Block) -> tuple:
    lines = block.text.split("\n")
    header: dict = {}
    for idx, line in enumerate(lines):
        if line == "---":
            return header, "\n".join(lines[idx + 1:])
        if ":" not in line:
            raise FamilyError(f"{block.path}:{block.line}: header line without ':' -> {line!r}")
        k, v = line.split(":", 1)
        k = k.strip()
        if k in header:
            raise FamilyError(f"{block.path}:{block.line}: duplicate header key {k!r}")
        header[k] = v.strip()
    raise FamilyError(f"{block.path}:{block.line}: no '---' line ends the header")


def parse_exemplar(block: Block) -> Exemplar:
    header, raw = split_header(block)
    m = RECORD_RE.match(raw)
    if not m:
        raise FamilyError(f"{block.path}:{block.line}: record bytes do not follow STYLE.md §2")
    return Exemplar(block.path, block.line, header, raw, m.group("q"), m.group("tool"), m.group("body"), m.group("guess"))


def parse_coverage(block: Block) -> list:
    rows = []
    for line in block.text.split("\n"):
        cells = [c.strip() for c in line.split("|")]
        if len(cells) == 5 and re.match(r"^\d", cells[0]):
            rows.append(CoverageRow(cells[0], cells[1], cells[2], cells[3], cells[4], block.path))
    return rows


def family_files(root: Path = TRACES) -> list:
    return sorted(root.glob("band-*/*.md"))


def dual_allowed(stage: str) -> bool:
    """STYLE.md v2.4 §6.1 (K2): a lane of this substage may have a Lean and a Python block: the dual bands, and
    the dual stages of the 2026-10-06 sympy.Max/Min ruling (`lane_spec.DUAL_STAGES`)."""
    return LS.dual_allowed(stage)


def _add_by_tool(table: dict, key: tuple, tool: str, value, what: str, where: str) -> None:
    """One entry per (stage, lane, tool); a second tool only in a dual band (the linter's L67 and L72)."""
    by_tool = table.setdefault(key, {})
    if tool in by_tool:
        raise FamilyError(f"{where}: second {what} for {key} tool {tool}")
    if by_tool and not dual_allowed(key[0]):
        raise FamilyError(f"{where}: second {what} for {key}: two tools for one lane only in {LS.dual_scope()} (STYLE §6.1)")
    by_tool[tool] = value


def load_family(files: list | None = None) -> Family:
    """Parse the given family files (default: all). A lane covered by two
    blocks of one tool, or a coverage row listed twice for one tool, is an
    error (the linter's L67 and L72), and so is a second tool outside the dual
    bands; the emitter never picks one of two contracts."""
    fam = Family()
    for path in files if files is not None else family_files():
        path = Path(path)
        fam.files.append(path)
        for b in fenced_blocks(path):
            if b.info == "lane":
                lane = LS.parse_lane(path, b.line, b.text)
                if lane.errors:
                    raise FamilyError(f"{path}:{b.line}: lane block: {lane.errors}")
                for key in lane.keys:
                    _add_by_tool(fam.blocks, key, lane.get("tool"), lane, "lane block", f"{path}:{b.line}")
            elif b.info == "record":
                fam.exemplars.append(parse_exemplar(b))
            elif b.info == "coverage":
                for row in parse_coverage(b):
                    _add_by_tool(fam.coverage_rows, (row.stage, row.lane), row.tool, row, "coverage row", f"{path}:{b.line}")
    return fam


def band_tools(stage: str) -> set:
    """STYLE.md §6.1: the tools a band allows. v2.4 (K2, the maintainer R-C): bands
    15, 16, 20, 23, 31 and 35 allow Python beside Lean, and so do the dual stages of `LS.DUAL_STAGES` (maintainer ruling
    6, 2026-11-06: 17.3, 25.16, 26.15 in bands 9-30)."""
    band = int(stage.split(".")[0])
    if band <= 8:
        return {"python"}
    if LS.dual_allowed(stage):
        return {"lean", "python"}
    if band <= 30:
        return {"lean"}
    return {"python", "lean"}
