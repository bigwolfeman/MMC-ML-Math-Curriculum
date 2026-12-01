"""The hash-seed scan of admitted Python tool records (Spec 03 T-103, STYLE L98).

    ./.venv/bin/python scripts/trace_design/hash_scan.py ADM [ADM ...] [--sample N] [--shuffle-seed 0]
        [--hashseeds 0,1] [--workers 2] [--stages 35.1,8.5] [--out FILE.md] [--json FILE]

A tool record's `<tool_response>` is the program's stdout, and the model
learns to predict it (DESIGN-GUIDE §1.2). So the stdout must be a function
of the program that a reader can compute. Two things break that:

- **Hash-seed text.** The iteration order of a `str` set (and of a dict built
  by iterating one) comes from `PYTHONHASHSEED`. Admission runs every body at
  seed 0, so a body whose text changes with the seed passes every other
  check (N-1, N-2).
- **Table order.** A small `int` set prints the same at every seed, but in
  CPython's hash-table layout (`{0, 9, 3, 6}`), not in the order of the math
  (N-3).

This scan runs every admitted Python body of each admission dir in the
real sandbox (`tool_records.pyexec`, the executor admission uses; never
`exec()`), once per hash seed, and reports per (stage, lane): bodies whose
stdout differs between the seeds, and printed set displays (and dict
displays, judged on their keys: spec §3.5) that are not in sorted order
(`set_displays`, the one reader of display order; lint L98 imports it). The exit status is 1 when any body differs, any display is
unsorted or unreadable, or any body fails to run; 0 only when every body ran
and none of these was found.

ADM is an admission dir (`ADM/admitted/*.jsonl`) or an `admitted` dir itself.
Rows are read in the order given, files sorted within each dir. `--sample N`
shuffles the Python rows with `random.Random(shuffle_seed)` and keeps the
first N (the 2026-09-29 measurement: 6,000 rows, shuffle seed 0).

What "sorted" means. A display passes when its element order is the natural
sorted order (strings by code point, real numbers by value, tuples
lexicographically) OR sympy's `default_sort_key` order, which is the order
`sympy.FiniteSet` and a sympy-printed `set` use (`{2, sqrt(2)}` is sympy
order, not numeric order). Both are canonical: a reader who knows the rule
can write the response. A display whose elements cannot be read is
`unreadable`; the scan and L98 fail it rather than pass it unjudged.
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

# ---------------------------------------------------------------- reading set displays


@dataclass(frozen=True)
class Display:
    """One `{...}` display in a program's stdout."""

    text: str  # the display as printed
    kind: str  # "set" or "dict" (a dict display is judged on its keys)
    cls: str  # element class: str, int, number, tuple, symbolic, mixed, empty
    ordered: bool | None  # None: the elements could not be read
    why: str  # for an unreadable display, what could not be read


class _Unreadable(Exception):
    pass


# Nodes an element may hold before sympy reads it. A whitelist, so reading a
# printed display never evaluates an attribute, subscript, lambda or dunder
# name (the RL stack will scan model-written output with this function).
_EXPR_NODES = (ast.Expression, ast.Constant, ast.Name, ast.Load, ast.BinOp, ast.UnaryOp, ast.Call,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd, ast.Tuple)


def _sympy_value(node: ast.AST):
    import sympy

    text = ast.unparse(node)
    for n in ast.walk(ast.parse(text, mode="eval")):
        if not isinstance(n, _EXPR_NODES):
            raise _Unreadable(f"{type(n).__name__} in element {text!r}")
        if isinstance(n, ast.Name) and n.id.startswith("_"):
            raise _Unreadable(f"name {n.id!r} in element {text!r}")
        if isinstance(n, ast.Call) and not isinstance(n.func, ast.Name):
            raise _Unreadable(f"call of a non-name in element {text!r}")
        if isinstance(n, ast.Constant) and not isinstance(n.value, (int, float)):
            raise _Unreadable(f"constant {n.value!r} inside element {text!r}")
    try:
        return sympy.sympify(text, locals={"Fraction": sympy.Rational})
    except (sympy.SympifyError, SyntaxError, TypeError, ValueError) as exc:
        raise _Unreadable(f"sympy cannot read element {text!r}: {type(exc).__name__}") from None


def _element(node: ast.AST):
    """(class, value) of one element: ("str", s), ("num", sympy real number),
    ("tuple", (element, ...)) or ("expr", sympy expression)."""
    import sympy

    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return "str", node.value
    if isinstance(node, ast.Constant) and isinstance(node.value, bool):
        return "expr", sympy.true if node.value else sympy.false
    if isinstance(node, ast.Tuple):
        return "tuple", tuple(_element(e) for e in node.elts)
    if isinstance(node, (ast.Set, ast.Dict, ast.List)):
        raise _Unreadable(f"a nested {type(node).__name__.lower()} element {ast.unparse(node)!r}")
    v = _sympy_value(node)
    if getattr(v, "is_number", False) and (v.is_extended_real is True):
        return "num", v
    return "expr", v


def _natural_key(e):
    cls, v = e
    if cls == "num":
        return (0, v)
    if cls == "str":
        return (1, v)
    if cls == "tuple":
        return (2, tuple(_natural_key(x) for x in v))
    raise TypeError("no natural order")


def _sympy_obj(e):
    import sympy

    cls, v = e
    if cls == "str":
        raise TypeError("a string has no sympy order")
    if cls == "tuple":
        return sympy.Tuple(*(_sympy_obj(x) for x in v))
    return v


def _in_order(elems: list, key) -> bool | None:
    """True/False: the elements are / are not in `key` order; None: `key` does not order them."""
    try:
        keys = [key(e) for e in elems]
        return all(not bool(keys[i + 1] < keys[i]) for i in range(len(keys) - 1))
    except TypeError:
        return None


def _cls(elems: list) -> str:
    if not elems:
        return "empty"
    kinds = {c for c, _ in elems}
    if kinds == {"num"}:
        return "int" if all(v.is_Integer for _, v in elems) else "number"
    if len(kinds) == 1:
        return {"str": "str", "tuple": "tuple", "expr": "symbolic"}[kinds.pop()]
    return "mixed"


def _judge(node: ast.AST, text: str) -> Display:
    from sympy import default_sort_key

    kind = "dict" if isinstance(node, ast.Dict) else "set"
    items = node.keys if kind == "dict" else node.elts
    try:
        if any(k is None for k in items):
            raise _Unreadable("a `**` unpacking in a dict display")
        elems = [_element(e) for e in items]
    except _Unreadable as exc:
        return Display(text, kind, "unreadable", None, str(exc))
    natural = _in_order(elems, _natural_key)
    sym = _in_order(elems, lambda e: default_sort_key(_sympy_obj(e)))
    if natural is None and sym is None:
        return Display(text, kind, _cls(elems), None, "neither natural nor sympy order compares these elements")
    return Display(text, kind, _cls(elems), bool(natural) or bool(sym), "")


def _brace_spans(text: str) -> list:
    """Outermost balanced `{...}` substrings of a text that is not one Python
    expression, skipping braces inside quotes."""
    out, depth, start, quote = [], 0, None, None
    for i, ch in enumerate(text):
        if quote:
            if ch == quote and text[i - 1] != "\\":
                quote = None
            continue
        if ch in "'\"":
            quote = ch
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                out.append(text[start:i + 1])
    return out


def _walk_displays(tree: ast.AST, src: str) -> list:
    out = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.Set, ast.Dict)):
            out.append(_judge(n, ast.get_source_segment(src, n) or ast.unparse(n)))
    return out


def set_displays(stdout: str, dicts: bool = False) -> list:
    """Every set display (and, with `dicts`, every dict display) printed in
    `stdout`, judged for order. A line that is a Python expression is read
    whole (nested displays included); another line is searched for balanced
    `{...}` spans, each read alone; a span that does not parse is one
    unreadable display."""
    out = []
    for line in stdout.splitlines():
        s = line.strip()
        if "{" not in s:
            continue
        try:
            tree = ast.parse(s, mode="eval")
        except SyntaxError:
            tree = None
        if tree is not None:
            found = _walk_displays(tree, s)
        else:
            found = []
            for span in _brace_spans(s):
                try:
                    found += _walk_displays(ast.parse(span, mode="eval"), span)
                except SyntaxError:
                    found.append(Display(span, "set", "unreadable", None, "the display does not parse as Python"))
        out += [d for d in found if dicts or d.kind == "set"]
    return out


def display_problems(stdout: str, dicts: bool = False) -> list:
    """L98's display half: one message per unsorted or unreadable display."""
    probs = []
    for d in set_displays(stdout, dicts):
        if d.ordered is None:
            probs.append(f"{d.kind} display {d.text[:80]!r} cannot be judged for order: {d.why}")
        elif not d.ordered:
            fix = "build it over sorted(...) keys" if d.kind == "dict" else "print sorted(...) or a sympy.FiniteSet"
            probs.append(f"{d.kind} display {d.text[:80]!r} is not in sorted order ({d.cls} elements; {fix})")
    return probs


# ---------------------------------------------------------------- the scan


def read_rows(dirs: list, stages: set | None = None) -> list:
    """(stage, lane, seed, body) of every admitted Python row, dirs in the
    given order and files sorted within each."""
    rows = []
    for d in dirs:
        d = Path(d)
        adm = d / "admitted" if (d / "admitted").is_dir() else d
        files = sorted(adm.glob("*.jsonl"), key=str)
        if not files:
            manifest = d / "manifest.json"
            if not (manifest.exists() and json.loads(manifest.read_text()).get("admitted") == 0):
                raise SystemExit(f"hash_scan: no admitted/*.jsonl under {d}, and no manifest that admits 0 rows")
            print(f"hash_scan: {d} admitted 0 rows (its manifest says so)", file=sys.stderr)
        for f in files:
            with open(f) as fh:
                for ln in fh:
                    if not ln.strip():
                        continue
                    r = json.loads(ln)
                    if r["tool"] != "python" or (stages and r["stage"] not in stages):
                        continue
                    rows.append((r["stage"], r["lane"], r["seed"], r["body"]))
    return rows


def run_bodies(bodies: list, hashseed: int, workers: int) -> dict:
    from olympiad_data.tool_records.pyexec import PyExecutor

    with PyExecutor(workers, hashseed=hashseed) as ex:
        return dict(zip(bodies, ex.run_many(bodies)))


def scan(rows: list, hashseeds: tuple, workers: int) -> dict:
    """Per (stage, lane): bodies, differing bodies, failed bodies, displays,
    unsorted and unreadable displays by class, and examples."""
    bodies = sorted({r[3] for r in rows})
    runs = [run_bodies(bodies, hs, workers) for hs in hashseeds]
    per: dict = collections.defaultdict(lambda: {"rows": 0, "differ": 0, "failed": 0, "displays": 0, "dict_displays": 0,
                                                 "unsorted": collections.Counter(), "unreadable": 0,
                                                 "examples": []})
    for st, ln, seed, body in rows:
        p = per[(st, ln)]
        p["rows"] += 1
        res = [r[body] for r in runs]
        if not all(r.ok for r in res):
            p["failed"] += 1
            if len(p["examples"]) < 6:
                p["examples"].append(f"seed {seed}: did not run: " + "; ".join(f"hashseed {hs} rc {r.rc} {r.exc or r.err[:80]}" for hs, r in zip(hashseeds, res)))
            continue
        if len({r.out for r in res}) > 1:
            p["differ"] += 1
            if len(p["examples"]) < 4:
                p["examples"].append(f"seed {seed}: " + " vs ".join(f"hashseed {hs} {r.out.strip()[:70]!r}" for hs, r in zip(hashseeds, res)))
        for d in set_displays(res[0].out, dicts=True):
            p["displays" if d.kind == "set" else "dict_displays"] += 1
            if d.ordered is None:
                p["unreadable"] += 1
                if len(p["examples"]) < 6:
                    p["examples"].append(f"seed {seed}: unreadable display {d.text[:70]!r}: {d.why}")
            elif not d.ordered:
                label = d.cls if d.kind == "set" else f"dict keys {d.cls}"
                p["unsorted"][label] += 1
                if len(p["examples"]) < 4:
                    p["examples"].append(f"seed {seed}: unsorted {label} display {d.text[:70]!r}")
    return per


def summary(per: dict) -> dict:
    s = {"rows": 0, "differ": 0, "failed": 0, "displays": 0, "dict_displays": 0, "unsorted": collections.Counter(), "unreadable": 0}
    for p in per.values():
        for k in ("rows", "differ", "failed", "displays", "dict_displays", "unreadable"):
            s[k] += p[k]
        s["unsorted"].update(p["unsorted"])
    return s


def render(per: dict, args, n_all: int) -> str:
    s = summary(per)
    lines = [
        "# Hash-seed scan of admitted Python bodies",
        "",
        f"Command: `scripts/trace_design/hash_scan.py {' '.join(args.dirs)}"
        + (f" --sample {args.sample} --shuffle-seed {args.shuffle_seed}" if args.sample else "")
        + (f" --stages {args.stages}" if args.stages else "") + f" --hashseeds {args.hashseeds}`",
        "",
        f"Python rows read: {n_all}; scanned: {s['rows']}. Hash seeds: {args.hashseeds}. Executor: `tool_records.pyexec` (sandbox).",
        "",
        f"- bodies whose stdout differs between the hash seeds: **{s['differ']}**",
        f"- bodies that did not run cleanly: **{s['failed']}**",
        f"- printed set displays: {s['displays']}; dict displays: {s['dict_displays']}; not in sorted order: **{sum(s['unsorted'].values())}**"
        + (f" ({', '.join(f'{k} {v}' for k, v in sorted(s['unsorted'].items()))})" if s["unsorted"] else "")
        + f"; unreadable: **{s['unreadable']}**",
        "",
        "| stage | lane | rows | differ | failed | set / dict displays | unsorted | unreadable | examples |",
        "|---|---|---:|---:|---:|---:|---|---:|---|",
    ]
    for (st, ln), p in sorted(per.items(), key=lambda kv: (-(kv[1]["differ"] + sum(kv[1]["unsorted"].values()) + kv[1]["unreadable"] + kv[1]["failed"]), kv[0])):
        bad = p["differ"] + sum(p["unsorted"].values()) + p["unreadable"] + p["failed"]
        if not bad:
            continue
        uns = ", ".join(f"{k} {v}" for k, v in sorted(p["unsorted"].items())) or "0"
        ex = "<br>".join(e.replace("|", "\\|") for e in p["examples"][:3])
        lines.append(f"| {st} | `{ln}` | {p['rows']} | {p['differ']} | {p['failed']} | {p['displays']} / {p['dict_displays']} | {uns} | {p['unreadable']} | {ex} |")
    clean = sum(1 for p in per.values() if not (p["differ"] + sum(p["unsorted"].values()) + p["unreadable"] + p["failed"]))
    lines += ["", f"Lanes with no finding: {clean} of {len(per)}."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dirs", nargs="+", help="admission dirs (ADM/admitted/*.jsonl) or admitted dirs")
    ap.add_argument("--sample", type=int, default=0, help="keep N rows after a seeded shuffle (0: all rows)")
    ap.add_argument("--shuffle-seed", type=int, default=0)
    ap.add_argument("--hashseeds", default="0,1", help="comma list of PYTHONHASHSEED values, at least two")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--stages", default="", help="comma list of stages to keep")
    ap.add_argument("--out", help="write the markdown report here")
    ap.add_argument("--json", help="write per-lane counts as JSON here")
    args = ap.parse_args(argv)
    hashseeds = tuple(int(x) for x in args.hashseeds.split(","))
    if len(set(hashseeds)) < 2:
        ap.error("--hashseeds needs at least two different seeds")
    rows = read_rows(args.dirs, set(args.stages.split(",")) if args.stages else None)
    n_all = len(rows)
    if args.sample:
        random.Random(args.shuffle_seed).shuffle(rows)
        rows = rows[:args.sample]
    per = scan(rows, hashseeds, args.workers)
    text = render(per, args, n_all)
    s = summary(per)
    if args.out:
        Path(args.out).write_text(text)
    if args.json:
        Path(args.json).write_text(json.dumps({f"{st}|{ln}": {**p, "unsorted": dict(p["unsorted"])} for (st, ln), p in sorted(per.items())}, indent=1))
    print(text if not args.out else text.split("\n| stage")[0])
    bad = s["differ"] + sum(s["unsorted"].values()) + s["unreadable"] + s["failed"]
    print(f"HASH_SCAN rows {s['rows']} differ {s['differ']} failed {s['failed']} displays {s['displays']} dicts {s['dict_displays']} "
          f"unsorted {sum(s['unsorted'].values())} unreadable {s['unreadable']} -> {'FAIL' if bad else 'PASS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
