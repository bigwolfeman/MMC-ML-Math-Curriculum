"""Kernel-check many Lean record bodies in one Lean process on the 3070.

`scripts/trace_design/lean_check.sh` runs one file per body, so every body pays
the Mathlib import floor (3.2-3.9 s on the 3070, STYLE.md §5.5). Admission runs
thousands of bodies, so this runner puts a batch of bodies in one file:

    import Mathlib
    namespace R1
    <body 1 without its import line, plus its `u` theorem>
    end R1
    namespace R2
    ...
    #print axioms R1.t
    #print axioms R1.u
    ...

An `open` line inside `namespace ... end` is scoped to that namespace, so a
body's notation does not leak into the next one. The verdict of each theorem
is read from its own line range (errors, warnings other than the unused-variable
linter) and its `#print axioms` line (only propext, Classical.choice,
Quot.sound; STYLE.md §5.5). The bodies that fail in a batch are re-checked in
a batch of their own (and alone, when few), so an error that bleeds from one
namespace into the next does not reject a good body (`run_batch`).

A run that did not run (ssh failure, the time cap, no Lean output) is never a
verdict (STYLE.md §11): `run` raises `LeanNotRun`.

The response of a Lean record (Spec 03 R-1, maintainer 2026-09-30) is what the
kernel prints for the record's program checked as a file of its own: the tool
runtime writes the program to `RECORD_FILE` (`Main.lean`) in a fresh directory
and runs `lake env lean Main.lean` against the pinned project (`check_alone`).
A program that checks without a message prints nothing; the unused-variable
linter (the one warning a verdict accepts) prints its message. `run_batch`
reads each body's own messages from the batch (its lines only, not the `u`,
refutation or witness theorems beside it, and not the `#print axioms` lines),
and `lean_response` writes them as the kernel prints them for `Main.lean`.
`check_alone` is the reference: the S3-LN evidence compares the two.

Slots: the remote side takes one of the 3070's four `lean_check.sh` flock
slots (`/tmp/olympiad-lean-check/slot{0..3}.lock`), the same ones every other
agent's checks use; callers keep at most 2 batches in flight.

`VerdictCache` keeps the kernel's verdict of every item it saw, keyed by the
item's exact text and salted by the runner and the remote environment, so a
byte-identical body is checked once (admission's `--cache`, the trainer's
tool evaluation). It holds the real verdict and the body's own messages, so a
record's response is the same with or without it (W-15, maintainer 2026-10-05:
15.9's `decide` over `Equiv.Perm (Fin 7)` takes up to 20 s of kernel time).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

# The ssh destination of the Lean kernel box. Set OLYMPIAD_LEAN_HOST, or give
# that box the ssh alias `lean-host` in ~/.ssh/config.
HOST = os.environ.get("OLYMPIAD_LEAN_HOST", "lean-host")
# Bump when a change here can change a verdict; admission salts its Lean verdict cache with it.
RUNNER_VERSION = "lean-batch-3 (maxErrors=0, not-run items rerun, header-line attribution, body messages)"
REMOTE_PROJECT = "/mnt/bigdata/olympiad/lean"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
# The file name the tool runtime checks a record's program under; it is the
# path every message of the kernel's output starts with (Spec 03 R-1).
RECORD_FILE = "Main.lean"
LEAN_MSG = re.compile(r"^\S+\.lean:(\d+):(\d+): ((error|warning|info)(?:\(([^)]*)\))?): (.*)$")
LEAN_AXIOMS = re.compile(r"^'([^']+)' (depends on axioms: \[(.*)\]|does not depend on any axioms)")
LEAN_MS = re.compile(r"^lean_check: lean_ms=(\d+)$", re.M)

_REMOTE = r"""
export ELAN_HOME=/mnt/bigdata/lean/elan PATH=/mnt/bigdata/lean/elan/bin:$PATH
cd {project}
got=0
while [ $got = 0 ]; do
    for slot in 0 1 2 3; do
        exec 9>/tmp/olympiad-lean-check/slot$slot.lock
        if flock -n 9; then got=1; break; fi
        exec 9>&-
    done
    [ $got = 1 ] || sleep 0.$((RANDOM % 9 + 1))
done
status=0
start=$(date +%s%N)
timeout {cap} lake env lean -DmaxErrors=0 {file} || status=$?
end=$(date +%s%N)
rm -f {file}
echo "lean_check: lean_ms=$(( (end - start) / 1000000 ))" >&2
exit $status
"""


class LeanNotRun(Exception):
    """Lean did not run or did not speak: never a verdict, never cached."""


@dataclass
class Item:
    """One record's theorems: the body (with its import line) and extra
    theorems (`u`) appended inside the same namespace."""

    body: str
    extra: str = ""
    names: tuple = ("t",)


@dataclass(frozen=True)
class Message:
    """One kernel message of a body, at the body's own line numbers (line 1 is
    `import Mathlib`): `head` is the severity as printed (`warning`,
    `error`, `warning(tag)`), `text` the message with its continuation lines."""

    line: int
    col: int
    head: str
    text: str


@dataclass
class Verdict:
    ok: bool
    reason: str
    theorem: str = ""  # the failing theorem, when not ok
    ran: bool = True  # False: no error in the item's range and no axioms output, so Lean never reached it
    messages: tuple = ()  # the body's own messages (`Message`), from the run that gave this verdict


def lean_response(messages) -> str:
    """The response of a Lean record (Spec 03 R-1): the kernel's output for the
    body checked as `RECORD_FILE`, final newline removed. Empty when the body
    prints no message. One message is `Main.lean:<line>:<col>: <head>: <text>`."""
    return "\n".join(f"{RECORD_FILE}:{m.line}:{m.col}: {m.head}: {m.text}" for m in messages)


@dataclass
class BatchResult:
    verdicts: list
    lean_ms: int
    wall_ms: int
    n: int
    rc: object
    reruns: int = 0
    raw: str = field(default="", repr=False)


# The tool runtime of a Lean record: the program as `RECORD_FILE` in a fresh
# directory, `lake env lean` against the pinned project, one flock slot. Its
# stdout is the kernel's output; `lean_response` reproduces it from a batch.
_ALONE = r"""
export ELAN_HOME=/mnt/bigdata/lean/elan PATH=/mnt/bigdata/lean/elan/bin:$PATH
export ELAN_TOOLCHAIN=$(cat {project}/lean-toolchain)
got=0
while [ $got = 0 ]; do
    for slot in 0 1 2 3; do
        exec 9>/tmp/olympiad-lean-check/slot$slot.lock
        if flock -n 9; then got=1; break; fi
        exec 9>&-
    done
    [ $got = 1 ] || sleep 0.$((RANDOM % 9 + 1))
done
cd {dir}
status=0
timeout {cap} lake -d {project} env lean {name} > {dir}/stdout || status=$?
cat {dir}/stdout
cd /
rm -rf {dir}
exit $status
"""


@dataclass(frozen=True)
class AloneResult:
    rc: int
    stdout: str

    @property
    def response(self) -> str:
        """The kernel's output as a record's response (final newline removed)."""
        return self.stdout[:-1] if self.stdout.endswith("\n") else self.stdout


def check_alone(body: str, host: str = HOST, cap_s: int = 180) -> AloneResult:
    """Check one program exactly as the tool runtime does: written to
    `RECORD_FILE` (with a final newline) in a fresh directory and run with
    `lake env lean`, no `#print axioms`, no other body. Returns Lean's exit
    status and its stdout. An ssh failure or a missing exit status raises
    `LeanNotRun`."""
    if not body.startswith("import "):
        raise ValueError("a record program starts with its import line (STYLE.md §5.1)")
    remote = f"/tmp/olympiad-lean-check/alone-{time.time_ns()}"
    up = subprocess.run(["ssh", "-o", "ConnectTimeout=15", host, f"mkdir -p {remote} && cat > {remote}/{RECORD_FILE}"],
                        input=body + "\n", capture_output=True, text=True, timeout=120)
    if up.returncode != 0:
        raise LeanNotRun(f"upload failed: {up.stderr.strip()[-200:]}")
    script = _ALONE.format(project=REMOTE_PROJECT, dir=remote, name=RECORD_FILE, cap=cap_s)
    try:
        p = subprocess.run(["ssh", "-o", "ConnectTimeout=15", host, "bash -s"], input=script, capture_output=True,
                           text=True, timeout=cap_s + 600)
    except subprocess.TimeoutExpired:
        raise LeanNotRun(f"ssh exceeded {cap_s + 600} s") from None
    if p.returncode not in (0, 1):
        raise LeanNotRun(f"Lean did not run alone (exit {p.returncode}): {(p.stdout + p.stderr).strip()[-300:]}")
    return AloneResult(p.returncode, p.stdout)


def remote_environment(host: str = HOST) -> str:
    """The toolchain, manifest hash and Mathlib revision of the remote project."""
    cmd = (f"cd {REMOTE_PROJECT} && echo toolchain=$(cat lean-toolchain) && "
           "echo manifest_sha256=$(sha256sum lake-manifest.json | cut -d' ' -f1) && "
           "python3 -c 'import json; print(\"mathlib=\" + [p[\"rev\"] for p in json.load(open(\"lake-manifest.json\"))[\"packages\"] if p[\"name\"] == \"mathlib\"][0])'")
    p = subprocess.run(["ssh", "-o", "ConnectTimeout=15", host, cmd], capture_output=True, text=True, timeout=90)
    if p.returncode != 0 or "mathlib=" not in p.stdout:
        raise LeanNotRun(f"remote environment unavailable: {(p.stderr.strip().splitlines() or [str(p.returncode)])[-1]}")
    return p.stdout.strip()


def environment_digest(env_text: str) -> str:
    return hashlib.sha256(env_text.encode()).hexdigest()[:16]


def _strip_import(body: str) -> str:
    lines = body.split("\n")
    if not lines or lines[0] != "import Mathlib":
        raise ValueError("a record body starts with `import Mathlib` (STYLE.md §5.1)")
    return "\n".join(lines[1:])


def build_file(items: list) -> tuple:
    """(file text, {index: (first line, last line)}) with 1-based lines."""
    lines = ["import Mathlib"]
    ranges = {}
    for i, it in enumerate(items):
        start = len(lines) + 1
        lines.append(f"namespace R{i}")
        lines += _strip_import(it.body).split("\n")
        if it.extra:
            lines += it.extra.split("\n")
        lines.append(f"end R{i}")
        ranges[i] = (start, len(lines))
    for i, it in enumerate(items):
        for name in it.names:
            lines.append(f"#print axioms R{i}.{name}")
    return "\n".join(lines) + "\n", ranges


def parse_output(out: str) -> tuple:
    msgs, axioms = [], {}
    cur = None
    for line in out.split("\n"):
        m = LEAN_MSG.match(line)
        if m:
            cur = {"line": int(m.group(1)), "col": int(m.group(2)), "head": m.group(3), "sev": m.group(4),
                   "text": m.group(6)}
            msgs.append(cur)
            continue
        am = LEAN_AXIOMS.match(line)
        if am:
            axioms[am.group(1)] = [a.strip() for a in am.group(3).split(",")] if am.group(3) else []
            cur = None
            continue
        if line.startswith("lean_check: "):
            cur = None
            continue
        if cur is not None:
            cur["text"] += "\n" + line
    return msgs, axioms


def run_file(text: str, cap_s: int, host: str = HOST) -> dict:
    remote = f"/tmp/olympiad-lean-check/adm-{time.time_ns()}.lean"
    t0 = time.monotonic()
    up = subprocess.run(["ssh", "-o", "ConnectTimeout=15", host, f"mkdir -p /tmp/olympiad-lean-check && cat > {remote}"],
                        input=text, capture_output=True, text=True, timeout=120)
    if up.returncode != 0:
        raise LeanNotRun(f"upload failed: {up.stderr.strip()[-200:]}")
    script = _REMOTE.format(project=REMOTE_PROJECT, cap=cap_s, file=remote)
    try:
        p = subprocess.run(["ssh", "-o", "ConnectTimeout=15", host, "bash -s"], input=script, capture_output=True,
                           text=True, timeout=cap_s + 600)
    except subprocess.TimeoutExpired:
        raise LeanNotRun(f"ssh exceeded {cap_s + 600} s") from None
    out = p.stdout + p.stderr
    ms = LEAN_MS.search(out)
    return {"rc": p.returncode, "out": out, "lean_ms": int(ms.group(1)) if ms else None,
            "wall_ms": int((time.monotonic() - t0) * 1000)}


def _verdicts(items: list, ranges: dict, res: dict) -> list:
    msgs, axioms = parse_output(res["out"])
    rc = res["rc"]
    if rc not in (0, 1) or (rc == 1 and not msgs) or (rc == 0 and not axioms):
        raise LeanNotRun(f"Lean did not run (exit {rc}): {res['out'].strip()[-300:]}")
    out = []
    for i, it in enumerate(items):
        a, b = ranges[i]
        # the namespace line stands where the body's `import Mathlib` stands, so body line k is batch line a + k - 1
        last = a + len(it.body.split("\n")) - 1
        own = tuple(Message(m["line"] - a + 1, m["col"], m["head"], m["text"]) for m in msgs if a <= m["line"] <= last)
        bad = [m for m in msgs if a <= m["line"] <= b and (m["sev"] == "error" or (
            m["sev"] == "warning" and not m["text"].startswith("Variable name `")))]
        if bad:
            out.append(Verdict(False, f"line {bad[0]['line'] - a}: {' '.join(bad[0]['text'].split())[:400]}",
                               _theorem_at(it, bad[0]["line"] - a), messages=own))
            continue
        verdict = Verdict(True, "ok", messages=own)
        for name in it.names:
            ax = axioms.get(f"R{i}.{name}")
            if ax is None:
                # No error of its own and no axioms line: Lean stopped before this item (the
                # 2026-09-26 trial lost 21 band-66 records to `maxErrors`). Not a verdict.
                verdict = Verdict(False, f"no `#print axioms` output for {name}", name, ran=False, messages=own)
                break
            extra = set(ax) - ALLOWED_AXIOMS
            if extra:
                verdict = Verdict(False, f"{name}: axioms outside the allowed set {sorted(extra)}", name, messages=own)
                break
        out.append(verdict)
    return out


def _theorem_at(item: Item, offset: int) -> str:
    """The theorem holding line `offset` of an item (1 = the namespace line)."""
    lines = ["namespace"] + _strip_import(item.body).split("\n") + (item.extra.split("\n") if item.extra else [])
    name = ""
    for ln in lines[:offset + 1]:  # the error's own line counts: an error on `theorem t ...` is t's
        m = re.match(r"^theorem (\S+)", ln)
        if m:
            name = m.group(1)
    return name


class VerdictCache:
    """Kernel verdicts keyed by the exact text of a checked item (its body, the
    theorems beside it and the names judged), salted by `RUNNER_VERSION` and
    the remote environment (`remote_environment`: toolchain, lake manifest,
    Mathlib revision).

    A hit needs a byte-identical item and returns the stored verdict: ok, the
    reason, the failing theorem and the body's own messages (from which
    `lean_response` writes the record's response). A stored failure is
    returned as that failure. A verdict Lean never reached (`ran` False) is
    refused by `put`, and a run that did not run raises `LeanNotRun`, so
    neither is ever stored (STYLE.md §11). `root` None keeps the verdicts in
    memory; a directory also keeps them on disk, one JSON file per item named
    by sha256(salt + key), the layout admission's `--cache <dir>/lean` had
    before this class."""

    def __init__(self, root, lean_env: str) -> None:
        if not lean_env:
            raise ValueError("a verdict cache is salted by the remote environment; got none")
        self.root = Path(root) if root else None
        if self.root:
            self.root.mkdir(parents=True, exist_ok=True)
        self.salt = hashlib.sha256((RUNNER_VERSION + "\0" + lean_env).encode()).hexdigest()[:16]
        self._mem: dict = {}
        self.hits = 0
        self.stored = 0

    @staticmethod
    def key(item: Item) -> str:
        return item.body + "\n\0" + item.extra + "\n\0" + " ".join(item.names)

    def _path(self, key: str):
        return self.root / (hashlib.sha256((self.salt + key).encode()).hexdigest() + ".json") if self.root else None

    def get(self, item: Item):
        """The stored verdict of this exact item, or None."""
        k = self.key(item)
        v = self._mem.get(k)
        if v is None:
            p = self._path(k)
            if p is None or not p.exists():
                return None
            d = json.loads(p.read_text())
            v = self._mem[k] = Verdict(d["ok"], d["reason"], d.get("theorem", ""),
                                       messages=tuple(Message(**m) for m in d["messages"]))
        self.hits += 1
        return v

    def put(self, item: Item, verdict: Verdict) -> None:
        if not verdict.ran:
            raise ValueError(f"a verdict Lean never reached is not a verdict and is never stored: {verdict.reason}")
        k = self.key(item)
        self._mem[k] = verdict
        p = self._path(k)
        if p is not None:
            # write then rename: a reader (another worker, a later run) sees the whole file or none of it
            tmp = p.with_name(f"{p.name}.{os.getpid()}.tmp")
            tmp.write_text(json.dumps({"ok": verdict.ok, "reason": verdict.reason, "theorem": verdict.theorem,
                                       "messages": [vars(m) for m in verdict.messages]}, ensure_ascii=False))
            os.replace(tmp, p)
        self.stored += 1

    def check_many(self, items: list, batch_size: int, runner=None, **kwargs) -> list:
        """A verdict per item: stored ones from the cache, the others from
        `runner` (`run_batch`; `kwargs` go to it) over the distinct missing
        items, `batch_size` per Lean run, each stored before it is returned."""
        if batch_size < 1:
            raise ValueError(f"batch_size must be >= 1, got {batch_size}")
        runner = run_batch if runner is None else runner
        found, todo = {}, {}
        for it in items:
            k = self.key(it)
            if k in found or k in todo:
                continue
            v = self.get(it)
            if v is None:
                todo[k] = it
            else:
                found[k] = v
        missing = list(todo.items())
        for start in range(0, len(missing), batch_size):
            chunk = missing[start:start + batch_size]
            result = runner([it for _, it in chunk], **kwargs)
            for (k, it), v in zip(chunk, result.verdicts, strict=True):
                self.put(it, v)
                found[k] = v
        return [found[self.key(it)] for it in items]


RERUN_ALONE_MAX = 8


def run_batch(items: list, host: str = HOST, per_item_s: float = 10.0) -> BatchResult:
    """Check every item.

    An item Lean never reached (`Verdict.ran` False) is not judged: the items
    of that kind are checked again in a batch of their own until each has run;
    one that does not run even alone raises LeanNotRun. An item that failed
    with an error of its own is re-checked once in a fresh batch of the
    failures, in reverse order (one more import floor), so an error that bled
    forward from a bad neighbour does not reject a good body; when at most
    `RERUN_ALONE_MAX` of them fail again, each is re-run alone as well. A
    rejected body failed in every run it had. `lean_ms` counts every Lean run
    of the call (the slot time it held); `wall_ms` is the first run's.
    """
    lean_ms, reruns = 0, 0
    first = {}

    def check(idx: list) -> None:
        nonlocal lean_ms
        sub = [items[i] for i in idx]
        t1, r1 = build_file(sub)
        res = run_file(t1, int(min(1800, 60 + per_item_s * len(sub))), host)
        first.setdefault("res", res)
        lean_ms += res["lean_ms"] or 0
        for i, v in zip(idx, _verdicts(sub, r1, res)):
            verdicts[i] = v

    verdicts = [None] * len(items)
    check(list(range(len(items))))
    ran_alone = set() if len(items) > 1 else {0}

    def settle_not_run() -> None:
        nonlocal reruns
        while True:
            idle = [i for i, v in enumerate(verdicts) if not v.ran]
            if not idle:
                return
            if len(idle) == 1:
                if idle[0] in ran_alone:
                    raise LeanNotRun(f"item {idle[0]} gave no verdict even alone: {verdicts[idle[0]].reason}")
                ran_alone.add(idle[0])
            reruns += len(idle)
            check(idle)

    settle_not_run()
    bad = [i for i, v in enumerate(verdicts) if not v.ok]
    if bad and not (len(bad) == 1 and bad[0] in ran_alone):
        bad = bad[::-1]  # an error that bleeds forward from item k now lands on items checked before k
        reruns += len(bad)
        check(bad)
        if len(bad) == 1:
            ran_alone.add(bad[0])
        settle_not_run()
        bad = [i for i in bad if not verdicts[i].ok]
    if bad and len(bad) <= RERUN_ALONE_MAX:
        for i in bad:
            if i in ran_alone:
                continue
            reruns += 1
            ran_alone.add(i)
            check([i])
            if not verdicts[i].ran:
                raise LeanNotRun(f"item {i} gave no verdict alone: {verdicts[i].reason}")
    res = first["res"]
    return BatchResult(verdicts, lean_ms, res["wall_ms"], len(items), res["rc"], reruns, res["out"])
