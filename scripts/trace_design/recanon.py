"""Re-render every record of the given family files to STYLE.md v2, mechanically.

For each ```record block:

* sampler records: the question is rebuilt from the live draw plus the seed's
  phrase from the production bank (STYLE.md §2.1: phrase
  `bank[(seed // 2) % len(bank)]`, suffix when `seed % 2 == 0`); the guess is
  rebuilt from the DSL answer (U+2212 minus);
* beside records: the old phrase (the v1 interim bank and keying, or the v2
  one) is stripped from the stored question and the seed's v2 phrase is put
  back; the corrected question and the guess are otherwise kept;
* Python bodies are printed canonically (STYLE.md §4.1, the vendored printer);
* `kind: polarity` becomes `kind: verdict` and the `polarity:` line is dropped
  (a verdict record is checked against its lane's verdict table, §5.3);
* `tokens:` is recounted with the SmolLM2 tokenizer.

Nothing else changes: bodies other than Python layout, holes, notes, controls,
coverage and prose are left for the writer. Then run lint_records.py.

    ./.venv/bin/python scripts/trace_design/recanon.py docs/.../band-02-arithmetic/multiplication.md
    ./.venv/bin/python scripts/trace_design/recanon.py --check FILE.md   # report, write nothing
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lint_records as L  # noqa: E402
from canon_printer import canonical_python  # noqa: E402

BLOCK = re.compile(r"^```record\n(.*?)\n```$", re.S | re.M)


def strip_any_phrase(question: str, seed: int, tool: str, bank: dict, dual: bool) -> str:
    """The corrected question of a beside record without whichever phrase it
    carries (v2 keying first, then the v1 interim keying)."""
    got = L.strip_phrase(question, seed, tool, bank, dual=dual)
    if got is not None:
        return got
    L.CFG.v2 = False
    try:
        got = L.strip_phrase(question, seed, tool, L.INTERIM_PHRASES, dual=dual)
    finally:
        L.CFG.v2 = True
    if got is None:
        raise ValueError(f"beside question carries neither the v1 nor the v2 phrase of seed {seed}: {question[:80]!r}")
    return got


def rerender(block: str, sampler, bank: dict, stats: dict) -> str:
    head, raw = block.split("\n---\n", 1)
    header = [ln.split(":", 1) for ln in head.split("\n")]
    h = {k.strip(): v.strip() for k, v in header}
    m = L.RECORD_RE.match(raw)
    if not m:
        stats["unparsed"] += 1
        return block
    tool, seed = h["tool"], int(h["seed"])
    body = m.group("body")
    if tool == "python":
        body = canonical_python(body)
    if h["source"] == "sampler":
        draw = sampler.draw(h["stage"], seed, h.get("lane"))  # keyed (stage, lane, seed): STYLE §6.5
        if draw["lane"] != h.get("lane"):  # no generator draws the record's lane at its seed: leave it for L11
            stats["unparsed"] += 1
            return block
        question = L.expected_question(draw["question"], seed, tool, bank, dual=L.repo_lane_is_dual(h["stage"], h.get("lane", "")))
        guess = L.to_render_minus(draw["answer"])
    else:
        dual = L.repo_lane_is_dual(h["stage"], h.get("lane", ""))
        question = L.expected_question(strip_any_phrase(m.group("q"), seed, tool, bank, dual), seed, tool, bank, dual=dual)
        guess = m.group("guess")
    new_raw = f"{question}\n<|tool|>{tool}\n{body}\n<|/tool|>\n<|A|>{guess}<|/A|>{L.EOS}"
    lines = []
    for k, v in header:
        k = k.strip()
        if k == "polarity":
            stats["polarity"] += 1
            continue
        if k == "kind" and v.strip() == "polarity":
            v = " verdict"
        if k == "tokens":
            v = f" {sampler.count(new_raw)}"
        lines.append(f"{k}:{v}")
    if new_raw != raw:
        stats["changed"] += 1
    stats["records"] += 1
    return "\n".join(lines) + "\n---\n" + new_raw


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--check", action="store_true", help="report what would change, write nothing")
    args = ap.parse_args()
    sampler = L.Sampler()
    bank = L.parse_phrases()
    for f in args.files:
        path = Path(f)
        text = path.read_text()
        stats = {"records": 0, "changed": 0, "polarity": 0, "unparsed": 0}
        new = BLOCK.sub(lambda mm: "```record\n" + rerender(mm.group(1), sampler, bank, stats) + "\n```", text)
        if not args.check and new != text:
            path.write_text(new)
        print(f"{f}: {stats['records']} records, {stats['changed']} re-rendered, {stats['polarity']} polarity headers converted to verdict, {stats['unparsed']} unparsed{' (check only)' if args.check else ''}")


if __name__ == "__main__":
    main()
