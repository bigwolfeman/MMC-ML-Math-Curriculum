"""Census of the W-ADM pool rules over an admitted pool: what each rule and each off-by-default setting removes, by band.

    ./.venv/bin/python scripts/trace_design/pool_rule_census.py <pool dir> [--json OUT]

It calls the rule functions of `olympiad_data.tool_records.pool_rules`, so a census and the rule cannot differ.
Tables (Markdown, stdout):

* removal: rows per band, and the rows `over_model_context` and `duplicate_row` take (the always-on rules), the
  latter split into copies inside one stage and copies of a lower stage's row.
* one_step (W1/W2 pool-wide, `--one-step-digits 5`): rows over 5 digits per band and tool, and the share of the band.
* D9 length budgets: rows whose trained form is over 768, 1,024, 1,536 and 2,048 tokens, per band.
* D5: on the rows the always-on rules keep, the rows (and lanes) a per-program cap k = 2, 3, 5 and a distinct-share
  floor s = 0.3, 0.5 would remove, per band.
* held-out leak: for `seed % 10`, the bare-question hash and the split key, the held-out rows (modulus 10) whose
  question, program or instance is a training row of the same stage.

A pool admitted before W-ADM has no `instance` or `split_key`: the census then reads only questions and programs.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

from olympiad_data.tool_records import pool_rules as PR
from olympiad_data.tool_records import trained_form as TF

BUDGETS = (768, 1024, 1536, 2048)
CAPS = (2, 3, 5)
SHARES = (0.3, 0.5)


def load(pool: Path) -> list:
    rows = []
    for path in sorted((pool / "admitted").glob("*.jsonl"), key=lambda p: PR.stage_sort_key(p.stem)):
        rows += [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return rows


def by_band(rows, picked) -> collections.Counter:
    return collections.Counter(PR.band_of(rows[i]["stage"]) for i in picked)


def table(title: str, cols: list, data: dict, bands: list) -> str:
    out = [f"### {title}", "", "| band | " + " | ".join(cols) + " |", "|---:|" + "---:|" * len(cols)]
    for b in bands:
        out.append(f"| {b} | " + " | ".join(str(data[c].get(b, 0)) for c in cols) + " |")
    out.append("| all | " + " | ".join("-" if c.startswith("%") else str(sum(data[c].values())) for c in cols) + " |")
    return "\n".join(out) + "\n"


def leak(rows, held) -> dict:
    trained = collections.defaultdict(lambda: collections.defaultdict(set))
    for r, h in zip(rows, held):
        if not h:
            for f, v in (("question", PR.row_bare_question(r)), ("body", r["body"]), ("instance", r.get("instance"))):
                if v:
                    trained[r["stage"]][f].add(v)
    out = {"heldout": sum(held)}
    for f in ("question", "body", "instance"):
        out[f] = sum(1 for r, h in zip(rows, held) if h and (
            (PR.row_bare_question(r) if f == "question" else r.get(f)) in trained[r["stage"]][f]))
    out["any"] = sum(1 for r, h in zip(rows, held) if h and (
        PR.row_bare_question(r) in trained[r["stage"]]["question"] or r["body"] in trained[r["stage"]]["body"]
        or (r.get("instance") and r["instance"] in trained[r["stage"]]["instance"])))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pool", type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args(argv)
    rows = load(args.pool)
    limit = TF.model_context_limit()
    bands = sorted({PR.band_of(r["stage"]) for r in rows})
    total = collections.Counter(PR.band_of(r["stage"]) for r in rows)
    out = {"pool": str(args.pool), "rows": len(rows), "context_limit": limit}
    md = [f"# Pool rule census: {args.pool} ({len(rows)} rows, model context {limit})\n"]

    over = PR.over_context(rows, limit)
    alive = [i for i in range(len(rows)) if i not in over]
    dup = {alive[j]: d for j, d in PR.duplicates([rows[i] for i in alive]).items()}
    cross = {i for i, d in dup.items() if d.split(" as ")[1].split("/")[0] != rows[i]["stage"]}
    kept = [i for i in alive if i not in dup]
    out["removal"] = {"over_model_context": len(over), "duplicate_row": len(dup), "duplicate_cross_stage": len(cross)}
    data = {"rows": total, "over_model_context": by_band(rows, over), "duplicate_row": by_band(rows, dup),
            "of which cross-stage": by_band(rows, cross), "kept": by_band(rows, kept)}
    md.append(table("Always-on removals", list(data), data, bands))

    steps = PR.one_step(rows, 5)
    data = {"rows": total}
    for tool in ("python", "lean"):
        data[f"{tool} rows"] = collections.Counter(PR.band_of(r["stage"]) for r in rows if r["tool"] == tool)
        data[f"{tool} > 5 digits"] = by_band(rows, [i for i in steps if rows[i]["tool"] == tool])
    data["> 5 digits"] = by_band(rows, steps)
    share = {b: round(100 * data["> 5 digits"].get(b, 0) / total[b], 2) for b in bands}
    data["% of band"] = share
    out["one_step"] = {"removed": len(steps), "share_by_band": share,
                       "bands_at_or_over_2pct": [b for b in bands if share[b] >= 2.0]}
    md.append(table("One-step response rule (W1/W2 pool-wide, numeral over 5 digits)", list(data), data, bands))

    data = {"rows": total}
    for budget in BUDGETS:
        data[f"> {budget}"] = collections.Counter(PR.band_of(r["stage"]) for r in rows if r["trained_tokens"] > budget)
    out["length"] = {str(b): sum(data[f"> {b}"].values()) for b in BUDGETS}
    longest = max(rows, key=lambda r: r["trained_tokens"])
    out["longest"] = {"key": PR.row_key(longest), "trained_tokens": longest["trained_tokens"]}
    md.append(table("D9 length budgets (trained tokens, SmolLM2 render)", list(data), data, bands))

    base = [rows[i] for i in kept]
    data = {"rows kept": collections.Counter(PR.band_of(r["stage"]) for r in base)}
    lanes_of = lambda picked: collections.Counter(PR.band_of(k[0]) for k in {  # noqa: E731
        (base[i]["stage"], base[i]["lane"], base[i]["tool"]) for i in picked})
    d5 = {}
    for k in CAPS:
        hit = PR.body_cap(base, k)
        data[f"cap k={k} rows"], data[f"cap k={k} lanes hit"] = by_band(base, hit), lanes_of(hit)
        d5[f"cap{k}"] = {"rows": len(hit), "lanes_hit": sum(lanes_of(hit).values()),
                         "by_tool": dict(collections.Counter(base[i]["tool"] for i in hit))}
    for s in SHARES:
        hit = PR.distinct_share(base, s)
        data[f"share {s} rows"], data[f"share {s} lanes"] = by_band(base, hit), lanes_of(hit)
        d5[f"share{s}"] = {"rows": len(hit), "lanes_removed": sum(lanes_of(hit).values()),
                           "by_tool": dict(collections.Counter(base[i]["tool"] for i in hit))}
    out["d5"] = d5
    md.append(table("D5 per-program cap and distinct-share floor (on the rows the always-on rules keep)",
                    list(data), data, bands))

    keys = [r.get("split_key") for r in base]
    splits = {"seed % 10": [r["seed"] % 10 == 0 for r in base],
              "bare-question hash": [PR.heldout_key(PR.question_split_key(PR.row_bare_question(r)), 10) for r in base]}
    if all(keys):
        splits["split_key"] = [PR.heldout_key(k, 10) for k in keys]
    else:
        splits["split_key (computed here)"] = [PR.heldout_key(k, 10) for k in PR.split_keys(base)]
    out["leak"] = {name: leak(base, held) for name, held in splits.items()}
    md.append("### Held-out leak at modulus 10 (held-out rows whose question, program or instance trains in its stage)\n")
    md.append("| split | held-out rows | question | program | instance | any |\n|---|---:|---:|---:|---:|---:|")
    for name, v in out["leak"].items():
        md.append(f"| {name} | {v['heldout']} | {v['question']} | {v['body']} | {v['instance']} | {v['any']} |")
    print("\n".join(md))
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
