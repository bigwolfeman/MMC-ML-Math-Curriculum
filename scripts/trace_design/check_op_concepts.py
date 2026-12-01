"""One op per concept (STYLE §5.6, W-DUP): find pairs of Lean value ops that state one value of one question in two ops.

Two ops A and B state one concept when B, built on an admitted row of A (A's question, A's references, A's value),
accepts the row: B computes the same value from the same question numbers. B must refuse a wrong value on the same
row (every integer of the value moved by one), else its acceptance says nothing; such an op is listed as UNGUARDED.

Usage (cwd = a worktree, PYTHONPATH=src):
    check_op_concepts.py [--allow FILE] [--per-op K] OUT_DIR...
OUT_DIR is an admission output (`<OUT_DIR>/admitted/<stage>.jsonl`). The family files are the tree's own; a row whose
op no longer rebuilds its body is skipped and counted (a pool built at another commit). The allow file has one line
per reviewed pair, `A B  reason`; a pair it lists is reported as ALLOWED. A pair where B accepts every read row of A
is SAME-CONCEPT; one where B accepts only some is WEAK (a coincidence on small numbers or a shared special case;
printed, not failed). Exit 1 on a SAME-CONCEPT pair the file does not list.
"""
from __future__ import annotations

import argparse
import collections
import json
import signal
import sys
from pathlib import Path

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T


def wrong(text: str) -> str:
    """Every integer of `text` moved by one: a value of the same type that is not the row's."""
    out, num = [], ""
    for ch in text + " ":
        if ch in "0123456789":
            num += ch
            continue
        if num:
            out.append(str(int(num) + 1))
            num = ""
        out.append(ch)
    return "".join(out).rstrip(" ")


# the refusals an op raises for a question it does not describe (its contract)
REFUSALS = (LL.LeanOpError, T.Unreadable, C.ValueError_, LS.FillError)
# an op built on another op's row is outside its contract; any other exception there is counted per op and printed
CRASHES: collections.Counter = collections.Counter()


def value_of(op: str, holes: list, guess: str):
    """The value argument `compile_lean_lane` gives the op: `[Lit]` of the row's holes for a lane-typed op, else the
    guess read with the op's own comparator type."""
    o = LL.LEAN_OPS[op]
    if o.comparator is LL.LANE_TYPED:
        return [LL.Lit(h) for h in holes]
    return C.read_guess(guess, o.comparator, None)


class BuildTimeout(Exception):
    """An op that computes for longer than BUILD_SECONDS on another op's numbers (a search sized by them)."""


BUILD_SECONDS = 2


def _alarm(signum, frame):
    raise BuildTimeout


def builds(op: str, args, holes: list, guess: str) -> bool:
    """Whether `op` states this row: it builds a statement for the question's numbers and this value."""
    old = signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(BUILD_SECONDS)
    try:
        LL.LEAN_OPS[op].build(args, value_of(op, holes, guess))
    except REFUSALS:
        return False
    except Exception as exc:  # noqa: BLE001 - out of contract; counted and printed, never silent
        CRASHES[(op, type(exc).__name__)] += 1
        return False
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
    return True


def rows_by_op(fam, outs, per_op: int) -> tuple:
    """{op: [(stage, question, refs, declarations, holes, guess)]}, at most `per_op` rows per op, each one a row
    whose op still rebuilds its body (counted in `skipped` otherwise: a pool built at another commit)."""
    got, skipped = collections.defaultdict(list), collections.Counter()
    for out in outs:
        for path in sorted((Path(out) / "admitted").glob("*.jsonl")):
            for line in open(path, encoding="utf-8"):
                r = json.loads(line)
                if r.get("tool") != "lean" or r.get("outcome") != LS.VALUE_OUTCOME:
                    continue
                block = fam.blocks.get((r["stage"], r["lane"]), {}).get("lean")
                if block is None or not block.op_lines or r["bind_line"] >= len(block.op_lines):
                    continue
                call = block.op_lines[r["bind_line"]].call
                name, refs = call[1], [x[1] for x in call[2]]
                if name not in LL.LEAN_OPS or LL.LEAN_OPS[name].kind != "value" or len(got[name]) >= per_op:
                    continue
                decl = block.declarations()
                try:
                    holes = list(LS.derive_holes(block, r["guess"]))
                    atoms = T.transcribe(r["question"], **decl)
                    args = [atoms.ref(x) for x in refs]
                    built = LL.LEAN_OPS[name].build(args, value_of(name, holes, r["guess"]))
                    body = built.statement.body(list(built.proof))
                except REFUSALS as exc:
                    skipped[(name, type(exc).__name__)] += 1
                    continue
                if body != r["body"]:
                    skipped[(name, "body_moved")] += 1
                    continue
                got[name].append((r["stage"], r["question"], refs, decl, holes, r["guess"]))
    return got, skipped


def find_pairs(got: dict) -> tuple:
    """(pairs {(A, B): [stage of the first accepted row of A, count]}, unguarded {B})."""
    pairs, unguarded = {}, set()
    for a, rows in sorted(got.items()):
        params = LL.LEAN_OPS[a].params
        rows = [(stage, [T.transcribe(q, **decl).ref(x) for x in refs], holes, guess)
                for stage, q, refs, decl, holes, guess in rows]
        for b, op in sorted(LL.LEAN_OPS.items()):
            if b == a or op.kind != "value" or op.params != params:
                continue
            for stage, args, holes, guess in rows:
                if not builds(b, args, holes, guess):
                    continue
                if builds(b, args, [wrong(h) for h in holes], wrong(guess)):
                    unguarded.add(b)
                    break
                hit = pairs.setdefault((a, b), [stage, 0])
                hit[1] += 1
    return pairs, unguarded


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("outs", nargs="+")
    ap.add_argument("--allow", type=Path)
    ap.add_argument("--per-op", type=int, default=3)
    a = ap.parse_args(argv)
    allow = {}
    if a.allow:
        for line in a.allow.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                x, y, *why = line.split()
                allow[frozenset((x, y))] = " ".join(why)
    fam = F.load_family(None)
    got, skipped = rows_by_op(fam, a.outs, a.per_op)
    pairs, unguarded = find_pairs(got)
    print(f"value ops with admitted rows: {len(got)}; rows read: {sum(map(len, got.values()))}; "
          f"skipped: {sum(skipped.values())} {dict(skipped)}")
    bad = weak = 0
    for (x, y), (stage, n) in sorted(pairs.items()):
        if frozenset((x, y)) in allow:
            tag = "ALLOWED"
        elif n < len(got[x]):  # a coincidence on some numbers (small values, a shared special case)
            tag = "WEAK"
            weak += 1
        else:
            tag = "SAME-CONCEPT"
            bad += 1
        print(f"{tag} {y} accepts {n}/{len(got[x])} admitted rows of {x} (first: {stage})"
              + (f"  [{allow[frozenset((x, y))]}]" if tag == "ALLOWED" else ""))
    for op in sorted(unguarded):
        print(f"UNGUARDED {op}: builds a wrong value as well as the right one (no value_disagrees check)")
    for (op, kind), n in sorted(CRASHES.items()):
        print(f"OUT-OF-CONTRACT {op}: {kind} on {n} foreign row(s) (counted as not stating the row)")
    print(f"SUMMARY {'FAIL' if bad else 'PASS'}: {bad} unreviewed pair(s) on every row, {weak} weak pair(s) on some "
          f"rows, {len(unguarded)} unguarded op(s) (not judged)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
