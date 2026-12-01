"""Render ```record blocks (STYLE.md §8.1) from real draws, so no byte is hand-copied.

The question (STYLE.md §2.1: the draw's question; a dual lane's ends with its
tool's identifier line, T-012; `--rules v1` fixtures keep the seed's phrase),
the guess (the DSL answer with U+2212 minus) and the token count all come from
the training path and STYLE.md.

v2.2: the body is the fill of the lane block (STYLE.md §8.4.5, L83). Pass the
family file that holds the block (`--family FILE`, or `family` in a batch
spec) and the script writes `lane_spec.fill_record_body(block, question,
guess)` and the kind of the outcome the guess selects. A body given by hand
(`--body`) is for drafting a block only: L83 fails any record that is not its
block's fill. `type`, `read` and `hole` are lane keys in v2.2 (§8.1); the
script refuses them in a spec.

One record:
    ./.venv/bin/python scripts/trace_design/make_record.py --stage 2.3 --seed 1 \
        --tool python --family docs/.../band-02-arithmetic/multiplication.md

A stage that registers several generators draws each of them at every seed
(STYLE.md §6.5); a record is keyed by (stage, lane, seed). Pass `--lane` (or
`lane` in a batch spec) to name the draw; without it the draw is generator 0's.
`--show-draw` prints the draw of every generator at the seed.

v2.4: the body is the fill of the block of the record's tool, with the draw
key (stage, lane, seed): a bind line with program variants (`alt=1|2|3`)
renders the variant the key picks. A dual lane (a Lean and a Python block,
bands 15, 16, 20, 23) renders a sampler record only for the tool the key
picks at that seed; the script names the tool and refuses the other, since
admission would never emit it (L83).

Spec 03 (STYLE §8.5): the body of an op lane (`op:` lines, no template) is the
op compiler's program for the draw, `ops.compile.compile_lane(block, question,
guess, key)`, the fill admission and the linter (L83) use for that lane.

Many records in one process (the sampler import is paid once): a JSON list of
objects with the same keys as the flags (stage, seed, lane, tool, family, kind,
body or body_file, note, question, answer), then
    ./.venv/bin/python scripts/trace_design/make_record.py --batch specs.json > blocks.md

A beside record (STYLE.md §6.3) passes `question` (the corrected question,
without the phrase) and `answer` (the sibling's answer in the canonical
sibling notation of STYLE.md §3.1); `note` is required and cites `§8 <id>`.
The script runs nothing: `lint_records.py` is the check.

Re-render every record of family files from the training path (after a lane
block, the phrase bank or the draw path changes):
    ./.venv/bin/python scripts/trace_design/make_record.py --rerender FILE... [--dry-run]
A record keeps its stage, seed, tool, source and note. A sampler record whose
seed now draws a different lane is NOT re-seeded: it is listed as LANE-MOVED
and left as it is, for the owner to pick a new seed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from canon_printer import canonical_python  # noqa: E402
from lint_records import (  # noqa: E402
    EOS, RECORD_RE, Sampler, expected_question, fenced_blocks, parse_phrases, split_header, strip_phrase, to_render_minus)

from olympiad_data.tool_records import lane_spec as LS  # noqa: E402
from olympiad_data.tool_records.ops import compile as OC  # noqa: E402

MOVED = {"type", "read", "hole"}  # lane keys since STYLE.md v2.2 (§8.1)
_BLOCKS: dict = {}


def _blocks_of(path: Path) -> list:
    if path not in _BLOCKS:
        _BLOCKS[path] = [LS.parse_lane(path, b.line, b.text) for b in fenced_blocks(path) if b.info == "lane"]
    return _BLOCKS[path]


def lane_block(family: str, stage: str, lane: str, tool: str) -> "LS.Lane":
    """The lane block of `family` that covers (stage, lane) with `tool`."""
    for blk in _blocks_of(Path(family)):
        if blk.get("stage") == stage and lane in blk.lanes and blk.get("tool") == tool:
            return blk
    raise SystemExit(f"{family}: no {tool} lane block for {stage} {lane}")


def lane_tools(stage: str, lane: str) -> set:
    """The tools of every lane block of every family file that covers (stage,
    lane): two tools make a dual lane (STYLE v2.4 §6.1)."""
    root = Path(__file__).resolve().parents[2] / "docs/specs/02-track-b-curriculum-and-rl/traces"
    return {b.get("tool") for f in sorted(root.glob("band-*/*.md")) for b in _blocks_of(f)
            if b.get("stage") == stage and lane in b.lanes}




def fill(block: "LS.Lane", question: str, guess: str, key: "LS.DrawKey") -> "LS.Filled":
    """The body the lane block emits for the draw: the op compiler's program
    for an op lane (Spec 03, STYLE §8.5), else the template fill (§8.4.5)."""
    if block.is_op_lane:
        return OC.compile_lane(block, question, guess, key).filled
    return LS.fill_record_body(block, question, guess, key)


def render(spec: dict, sampler: Sampler, bank: dict) -> str:
    stage, seed, tool = str(spec["stage"]), int(spec["seed"]), spec["tool"]
    moved = sorted(k for k in MOVED if spec.get(k))
    if moved:
        raise SystemExit(f"{stage}/{seed}: {moved} are lane-block keys since STYLE.md v2.2 (§8.1); declare them in the lane block")
    draw = sampler.draw(stage, seed, spec.get("lane"))
    if spec.get("lane") and draw["lane"] != spec["lane"]:
        raise SystemExit(f"{stage}/{seed}: no generator of the stage draws lane {spec['lane']!r} at seed {seed}; "
                         f"the seed draws {draw.get('lanes_at')}")
    beside = "question" in spec and spec["question"] is not None
    question = spec["question"] if beside else draw["question"]
    answer = spec["answer"] if beside else draw["answer"]
    guess = to_render_minus(answer)
    kind = spec.get("kind")
    dual = len(lane_tools(stage, draw["lane"])) == 2  # T-012: a dual lane's question carries its tool identifier
    if spec.get("family"):
        key = LS.DrawKey(stage, draw["lane"], seed, dual)
        if key.dual and not beside and key.tool() != tool:
            raise SystemExit(f"{stage}/{draw['lane']}/{seed}: a dual lane; the draw key picks {key.tool()} at this seed, "
                             f"so a {tool} sampler record would never be emitted (STYLE v2.4 §6.1, L83)")
        filled = fill(lane_block(spec["family"], stage, draw["lane"], tool), question, guess, key)
        body = filled.body
        kind = kind or ("value" if tool == "python" else LS.outcome_kind(filled.outcome))
    else:
        body = spec.get("body")
        if body is None:
            body = Path(spec["body_file"]).read_text()
        body = body.strip("\n")
        if tool == "python":
            body = canonical_python(body)
    q = expected_question(question, seed, tool, bank, dual=dual)
    raw = f"{q}\n<|tool|>{tool}\n{body}\n<|/tool|>\n<|A|>{guess}<|/A|>{EOS}"
    header = {
        "stage": stage,
        "lane": draw["lane"],
        "seed": seed,
        "source": "beside" if beside else "sampler",
        "tool": tool,
        "kind": kind or "value",
    }
    if spec.get("note"):
        header["note"] = spec["note"]
    header["tokens"] = sampler.count(raw)
    head = "\n".join(f"{k}: {v}" for k, v in header.items())
    return f"```record\n{head}\n---\n{raw}\n```"


def spec_of(path: Path, header: dict, text: str, bank: dict) -> dict:
    """The render spec that reproduces one record block of `path`."""
    m = RECORD_RE.match(text)
    if not m:
        raise SystemExit(f"{path}: record {header.get('stage')}/{header.get('seed')} does not parse")
    spec = {"stage": header["stage"], "seed": int(header["seed"]), "lane": header["lane"], "tool": header["tool"],
            "note": header.get("note")}
    has_block = any(b.info == "lane" for b in fenced_blocks(path))
    if has_block:
        spec["family"] = str(path)
    else:
        spec["body"], spec["kind"] = m.group("body"), header.get("kind")
    if header.get("source") == "beside":
        q = strip_phrase(m.group("q"), spec["seed"], spec["tool"], bank, dual=len(lane_tools(spec["stage"], spec["lane"])) == 2)
        if q is None:
            raise SystemExit(f"{path}: beside record {spec['stage']}/{spec['seed']} does not carry its seed's phrase "
                             "(v2: a dual lane's tool identifier line, T-012)")
        spec["question"], spec["answer"] = q, m.group("guess")
    return spec


def rerender(paths: list[str], sampler: Sampler, bank: dict, dry_run: bool) -> int:
    """Re-render every record block of `paths` in place. Returns the count of
    records left unchanged because their lane moved or their block does not
    fill (each is printed)."""
    moved = 0
    for name in paths:
        path = Path(name)
        lines = path.read_text().split("\n")
        changed = kept = 0
        for blk in reversed([b for b in fenced_blocks(path) if b.info == "record"]):
            header, _ = split_header(blk)
            text = blk.text.split("\n---\n", 1)[1]
            spec = spec_of(path, header, text, bank)
            drawn = sampler.draw(spec["stage"], spec["seed"], header["lane"])
            if header.get("source") != "beside" and drawn["lane"] != header["lane"]:
                moved += 1
                print(f"LANE-MOVED {path}:{blk.line} {spec['stage']}/{spec['seed']} {header['lane']} -> "
                      f"{drawn.get('lanes_at')}")
                continue
            try:
                new = render(spec, sampler, bank).split("\n")
            except (LS.TemplateError, OC.CompileError) as exc:  # reported and counted: the block is not fillable yet
                moved += 1
                print(f"FILL-ERROR {path}:{blk.line} {spec['stage']}/{spec['seed']}: {exc}")
                continue
            n_old = len(blk.text.split("\n")) + 2
            old = lines[blk.line - 1: blk.line - 1 + n_old]
            if old != new:
                changed += 1
                lines[blk.line - 1: blk.line - 1 + n_old] = new
            else:
                kept += 1
        if changed and not dry_run:
            path.write_text("\n".join(lines))
        print(f"{path}: {changed} re-rendered, {kept} unchanged{' (dry run)' if dry_run else ''}")
    return moved


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch")
    ap.add_argument("--stage")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--lane", help="the draw's lane: picks the generator of a multi-generator stage (STYLE §6.5)")
    ap.add_argument("--tool", choices=["python", "lean"])
    ap.add_argument("--family", help="the family file whose lane block fills the body (v2.2)")
    ap.add_argument("--kind", help="default: the kind of the outcome the guess selects")
    ap.add_argument("--body", help="file holding a hand-drafted body (drafting only: L83 checks the fill)")
    ap.add_argument("--note")
    ap.add_argument("--question", help="beside record: corrected question without the phrase")
    ap.add_argument("--answer", help="beside record: the sibling stage's DSL answer")
    ap.add_argument("--show-draw", action="store_true", help="print the draw (question, answer, lane) and exit")
    ap.add_argument("--rerender", nargs="+", metavar="FILE", help="re-render every record of these family files in place")
    ap.add_argument("--dry-run", action="store_true", help="with --rerender: report, write nothing")
    args = ap.parse_args()
    sampler = Sampler()
    bank = parse_phrases()
    if args.rerender:
        moved = rerender(args.rerender, sampler, bank, args.dry_run)
        print(f"NOT RE-RENDERED {moved}")
        raise SystemExit(1 if moved else 0)
    if args.show_draw:
        print(json.dumps(sampler.draws_at(args.stage, args.seed), ensure_ascii=False, indent=1))
        return
    if args.batch:
        specs = json.loads(Path(args.batch).read_text())
    else:
        specs = [{
            "stage": args.stage, "seed": args.seed, "lane": args.lane, "tool": args.tool, "kind": args.kind,
            "family": args.family, "body_file": args.body,
            "note": args.note, "question": args.question, "answer": args.answer,
        }]
    out = [render(s, sampler, bank) for s in specs]
    print("\n\n".join(out))


if __name__ == "__main__":
    main()
