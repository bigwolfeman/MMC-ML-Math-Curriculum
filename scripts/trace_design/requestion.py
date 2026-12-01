"""Refresh only the question line (and the token count) of sampler records.

`make_record.py --rerender` rebuilds a record from its lane block, which would
undo a deliberate edit in a linter fixture. This script keeps every byte of a
record except its first body line, which it replaces with the live training
draw's question plus the seed's phrase (STYLE.md §2.1), and it moves `tokens:`
by the token delta of that one line. Records whose `expect-fail` names L12 (a
fixture that tests the question line itself) and beside records are left as
they are. Used after the REVIEW-2 M-3 spin-path change.

    ./.venv/bin/python scripts/trace_design/requestion.py FILE... [--dry-run] [--rules v1]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lint_records import (  # noqa: E402
    CFG, RECORD_RE, Sampler, expected_question, fenced_blocks, parse_phrases, repo_lane_is_dual, split_header)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--rules", choices=["v1", "v2"], default="v2", help="v1: the interim phrase bank (the v1 fixture file)")
    args = ap.parse_args()
    CFG.v2 = args.rules == "v2"
    sampler, bank = Sampler(), parse_phrases()
    for name in args.files:
        path = Path(name)
        lines = path.read_text().split("\n")
        changed = 0
        for blk in reversed([b for b in fenced_blocks(path) if b.info == "record"]):
            header, text = split_header(blk)
            if header.get("source") != "sampler" or "L12" in header.get("expect-fail", "").split():
                continue
            m = RECORD_RE.match(text)
            if not m:
                print(f"SKIP {path}:{blk.line}: record does not parse")
                continue
            draw = sampler.draw(header["stage"], int(header["seed"]), header.get("lane"))  # keyed (stage, lane, seed): STYLE §6.5
            if draw["lane"] != header.get("lane"):
                print(f"SKIP {path}:{blk.line}: no generator draws lane {header.get('lane')!r} at seed {header['seed']} "
                      f"(the seed draws {draw.get('lanes_at')}); L11 names it")
                continue
            q = expected_question(draw["question"], int(header["seed"]), header["tool"], bank,
                                  dual=repo_lane_is_dual(header["stage"], header["lane"]))
            if q == m.group("q"):
                continue
            new_text = q + text[len(m.group("q")):]
            delta = sampler.count(new_text) - sampler.count(text)
            hdr_lines = blk.text.split("\n---\n", 1)[0].split("\n")
            hdr_lines = [f"tokens: {int(header['tokens']) + delta}" if ln.startswith("tokens:") else ln for ln in hdr_lines]
            new_block = ["```record", *hdr_lines, "---", *new_text.split("\n"), "```"]
            n_old = len(blk.text.split("\n")) + 2
            lines[blk.line - 1: blk.line - 1 + n_old] = new_block
            changed += 1
        if changed and not args.dry_run:
            path.write_text("\n".join(lines))
        print(f"{path}: {changed} question line(s) refreshed{' (dry run)' if args.dry_run else ''}")


if __name__ == "__main__":
    main()
