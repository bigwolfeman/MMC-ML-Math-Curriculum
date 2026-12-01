"""API coverage of admitted Python tool records (STYLE.md v2.4 §4.2), and the
manifest check.

    ./.venv/bin/python scripts/trace_design/api_coverage.py ADM_DIR [--manifest FILE] [--quiet]
    ./.venv/bin/python scripts/trace_design/api_coverage.py --bodies BODIES.jsonl [--manifest FILE] [--quiet]
    ./.venv/bin/python scripts/trace_design/api_coverage.py --check-manifest [--manifest FILE]

Coverage reads every admitted Python row of an admission snapshot
(`ADM_DIR/admitted/*.jsonl`, the `body` field) and prints, per kept name of the
manifest, the number of distinct program shapes that use it, the admitted
records and the stages:

    CALL <name> shapes S records R stages T
    BELOW <name> shapes S < min_shapes M

A shape is `api_surface.program_shape(body)`: the canonical print with each
numeral and exact-number constructor (`Fraction(1, 4)`) as `#`, each name that
is not a module root or builtin as `n1`, `n2`, ... in first-use order, numerals
inside strings as `#`, symbol names inside `sympy.symbols(...)` as their slots,
a data display as `&` and an arithmetic expression over numbers and names
(a polynomial, `7431 - 1451`) as `E` (STYLE §4.2, W-OPFIX). Coverage is a gate, not a report: the exit
status is 1 when any kept name is under its `min_shapes`, and every such name
has a BELOW line. A body that uses a name the manifest does not keep is named
with a NOTKEPT line and also fails the run (L94 should have stopped it).

`--bodies` reads programs that are not admitted rows: one JSON object per
line with `body`, an optional `honest` (default true; a program a design
check failed is false and is not counted, only reported as SKIPPED) and an
optional group name `op` (else `stage`). Spec 03 T-308 feeds it every op
emitter's output on the parity inputs, so the count is the shapes the op
table itself can emit per kept name. The CALL line then counts groups:

    CALL <name> shapes S records R groups G

`--check-manifest` checks the manifest itself: every public name of the four
modules of the running venv has an entry, the schema holds, the sympy version
matches, and every name the family files use (records and lane templates) is
kept. It prints `MANIFEST OK ...` and exits 0, or one PROBLEM line per finding
and exits 1.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_data.tool_records import api_surface as A  # noqa: E402


def admitted_rows(adm_dir: Path):
    """(group, body) of every admitted Python row of an admission snapshot; the group is the stage."""
    files = sorted((adm_dir / "admitted").glob("*.jsonl"))
    if not files:
        raise SystemExit(f"{adm_dir}: no admitted/*.jsonl (not an admission snapshot)")
    for f in files:
        with open(f) as fh:
            for line in fh:
                row = json.loads(line)
                if row.get("tool") == "python":
                    yield row["stage"], row["body"]


def body_rows(path: Path, skipped: collections.Counter):
    """(group, body) of every honest row of a `--bodies` file; a row with `honest: false` is counted in
    `skipped` by group and not yielded."""
    with open(path) as fh:
        for i, line in enumerate(fh, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if "body" not in row:
                raise SystemExit(f"{path}:{i}: a row without `body`")
            group = row.get("op", row.get("stage", ""))
            if row.get("honest", True) is False:
                skipped[group] += 1
                continue
            yield group, row["body"]


def coverage_of(rows, man: A.Manifest) -> tuple:
    """({name: {"shapes": set, "records": n, "stages": set}}, {name: n} of
    uses that are not kept, n rows read) over (group, body) rows."""
    per = collections.defaultdict(lambda: {"shapes": set(), "records": 0, "stages": set()})
    notkept = collections.Counter()
    shape_of: dict = {}
    n = 0
    for group, body in rows:
        n += 1
        if body not in shape_of:
            names = {u.name for u in A.uses(body, man)}
            shape_of[body] = (A.program_shape(body), names)
        shape, names = shape_of[body]
        for name in names:
            e = man.entries.get(name)
            if e is None or e.status != "keep":
                if not name.startswith("builtins."):
                    notkept[name] += 1
                continue
            p = per[name]
            p["shapes"].add(shape)
            p["records"] += 1
            p["stages"].add(group)
    return per, notkept, n


def coverage(adm_dir: Path, man: A.Manifest) -> tuple:
    """coverage_of over the admitted Python rows of an admission snapshot (groups are stages)."""
    return coverage_of(admitted_rows(adm_dir), man)


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adm_dir", nargs="?", help="an admission snapshot directory (holds admitted/*.jsonl)")
    ap.add_argument("--bodies", help="a JSON-lines file of programs (`body`, optional `honest`, `op`) instead of ADM_DIR")
    ap.add_argument("--manifest", default=str(A.MANIFEST))
    ap.add_argument("--check-manifest", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="print only BELOW, NOTKEPT and the summary")
    args = ap.parse_args(argv)
    man = A.load_manifest(args.manifest)
    if args.check_manifest:
        problems = A.check_manifest(man)
        for p in problems:
            print(f"PROBLEM {p}")
        if problems:
            print(f"MANIFEST FAIL {len(problems)} problem(s)")
            return 1
        keep = sum(e.status == "keep" for e in man.entries.values())
        print(f"MANIFEST OK {len(man.entries)} entries, {keep} keep, {len(man.entries) - keep} drop, "
              f"{len(A.required_names())} public names covered, sympy {man.sympy_version}")
        return 0
    if bool(args.adm_dir) == bool(args.bodies):
        ap.error("give exactly one of ADM_DIR and --bodies, unless --check-manifest")
    skipped: collections.Counter = collections.Counter()
    if args.bodies:
        per, notkept, rows = coverage_of(body_rows(Path(args.bodies), skipped), man)
    else:
        per, notkept, rows = coverage(Path(args.adm_dir), man)
    group_word = "groups" if args.bodies else "stages"
    below = []
    for e in man.keep():
        p = per.get(e.name, {"shapes": set(), "records": 0, "stages": set()})
        n = len(p["shapes"])
        if not args.quiet:
            print(f"CALL {e.name} shapes {n} records {p['records']} {group_word} {len(p['stages'])} bucket {e.bucket}")
        if n < e.min_shapes:
            below.append((e, n))
    for e, n in below:
        print(f"BELOW {e.name} shapes {n} < min_shapes {e.min_shapes} bucket {e.bucket}")
    for name, n in sorted(notkept.items()):
        print(f"NOTKEPT {name} records {n}")
    for group, n in sorted(skipped.items()):
        print(f"SKIPPED {group} rows {n} (not honest: a design check failed)")
    print(f"SUMMARY rows {rows} kept {len(man.keep())} below {len(below)} notkept {len(notkept)}"
          + (f" skipped {sum(skipped.values())}" if args.bodies else ""))
    return 1 if below or notkept else 0


if __name__ == "__main__":
    sys.exit(main())
