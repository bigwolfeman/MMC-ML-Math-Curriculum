"""Spec 03 §3.8 migration contract: compare an op-lane admission with the admission it replaces.

    ./.venv/bin/python scripts/trace_design/migration_compare.py BEFORE AFTER [--stages 6.9 6.11] [--md OUT]

BEFORE and AFTER are admission output directories (`admitted/<stage>.jsonl`, `rejects.jsonl`), or
directories of such directories (the T-101 baseline keeps one per band: `ignored/spec03/baseline/band-N/`).
Rows are keyed (stage, lane, seed, tool). `--stages` keeps the stages equal to, or below, each prefix
(`6.9` keeps 6.9 and 6.9.1).

The contract, per key the BEFORE side admits:
  lost          the AFTER side rejects it or never drew it (its reject code is printed);
  answer        the DSL answer (`dsl_answer`, or `guess` when absent) differs;
  stdout        both rows carry `response` and they differ (a §3.5 print change; listed per key);
  question      the question differs (expected only across a ruling that changed questions, e.g. R-10).
Also: keys the AFTER side admits that BEFORE did not (gained), and program shapes before/after.

Exit status 1 when any key is lost without a reject code or any answer changed: a lost key WITH a
reject code is a reported change, not a failure of this tool; the migration report names its reason.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_data.tool_records.api_surface import program_shape  # noqa: E402


def pool_dirs(path: Path) -> list[Path]:
    if (path / "admitted").is_dir():
        return [path]
    found = sorted(p for p in path.iterdir() if (p / "admitted").is_dir())
    if not found:
        raise SystemExit(f"{path}: no admitted/ directory, and no child with one")
    return found


def keep(stage: str, prefixes: list[str] | None) -> bool:
    return not prefixes or any(stage == p or stage.startswith(p + ".") for p in prefixes)


def load(path: Path, prefixes: list[str] | None) -> tuple[dict, dict]:
    rows, rejects = {}, {}
    for d in pool_dirs(path):
        for f in sorted((d / "admitted").glob("*.jsonl")):
            for line in f.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                if keep(r["stage"], prefixes):
                    key = (r["stage"], r["lane"], r["seed"], r["tool"])
                    if key in rows:
                        raise SystemExit(f"{f}: key {key} admitted twice")
                    rows[key] = r
        rj = d / "rejects.jsonl"
        if rj.exists():
            for line in rj.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                if keep(r["stage"], prefixes):
                    rejects[(r["stage"], r["lane"], r["seed"], r["tool"])] = (r["code"], r.get("detail", ""))
    return rows, rejects


def answer(r: dict) -> str:
    return r["dsl_answer"] if "dsl_answer" in r else r["guess"]


def compare(before: dict, after: dict, after_rejects: dict) -> dict:
    out = {"lost": [], "lost_uncoded": [], "answer": [], "stdout": [], "question": [], "gained": []}
    for key, b in sorted(before.items()):
        a = after.get(key)
        if a is None:
            # a draw whose lane has no block (coverage `none`, no lane line names it) is rejected with tool ""
            code = after_rejects.get(key) or after_rejects.get(key[:3] + ("",))
            (out["lost"] if code else out["lost_uncoded"]).append((key, code))
            continue
        if answer(a) != answer(b):
            out["answer"].append((key, answer(b), answer(a)))
        if "response" in a and "response" in b and a["response"] != b["response"]:
            out["stdout"].append((key, b["response"], a["response"]))
        if a["question"] != b["question"]:
            out["question"].append(key)
    out["gained"] = sorted(set(after) - set(before))
    return out


def shapes(rows: dict) -> int:
    return len({program_shape(r["body"]) for r in rows.values() if r["tool"] == "python"})


def report(before: dict, after: dict, res: dict, limit: int = 20) -> str:
    lines = [f"before {len(before)} admitted, after {len(after)} admitted",
             f"lost with a reject code {len(res['lost'])}; lost with none {len(res['lost_uncoded'])}",
             f"answer changed {len(res['answer'])}; stdout changed {len(res['stdout'])}; "
             f"question changed {len(res['question'])}; gained {len(res['gained'])}",
             f"Python program shapes: before {shapes(before)}, after {shapes(after)}"]
    codes = collections.Counter(c[0] for _, c in res["lost"])
    if codes:
        lines.append("lost by code: " + ", ".join(f"{k} {v}" for k, v in codes.most_common()))
    by_lane = collections.Counter((k[0], k[1]) for k, _ in res["lost"] + res["lost_uncoded"])
    for (st, ln), n in by_lane.most_common(limit):
        lines.append(f"  lost {st} {ln}: {n}")
    for name in ("lost_uncoded", "answer", "stdout"):
        for item in res[name][:limit]:
            lines.append(f"  {name}: {item}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("--stages", nargs="*")
    ap.add_argument("--md", type=Path, help="also write the report here")
    args = ap.parse_args(argv)
    before, _ = load(args.before, args.stages)
    after, after_rejects = load(args.after, args.stages)
    res = compare(before, after, after_rejects)
    text = report(before, after, res)
    print(text)
    if args.md:
        args.md.write_text(f"```text\n{text}\n```\n", encoding="utf-8")
    return 1 if res["lost_uncoded"] or res["answer"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
