"""Design checks for Python tool-record programs (Spec 03 T-102).

    ./.venv/bin/python scripts/trace_design/check_programs.py drafts DRAFTS.jsonl [--calls CALLS.txt] [--drops DROPS.tsv]
    ./.venv/bin/python scripts/trace_design/check_programs.py family FILE.md [FILE.md ...]
    ./.venv/bin/python scripts/trace_design/check_programs.py admission ADM [ADM ...] [--stages a,b] [--sample N]
    ./.venv/bin/python scripts/trace_design/check_programs.py items ITEMS.jsonl
    (every mode: [--workers 2] [--json FINDINGS.jsonl])

The lint proves a program prints the right value in the right form. It does
not see a program that looks like work and is not: a call that does nothing
on this instance, a number parked in a name nobody reads, a literal that
states the answer. This checker finds those (DESIGN-GUIDE N-5, N-6, N-7) and
repeats the cheap STYLE §4 checks so a draft can be judged before it becomes
a lane. It was `/tmp/claude-1000/api/check_drafts.py` v5 (the B2 review);
the checks are the same, the programs now run in the sandbox
(`tool_records.pyexec`, hash seed 0, as admission runs them), and the
program sources are three:

- `drafts`: a design bucket, one JSON object per line: `{"call":
  "sympy.factorint", "stage": "16.3", "lane": "...", "seed": 7, "type":
  "set", "read": null, "program": "...", "sibling": false, "question":
  "...", "answer": "...", "wording": [...], "wording_reason": "..."}`. A
  non-sibling draft is re-drawn on the training path (`draw.Drawer`), and its
  host lane must have a Python record (coverage row not `none`/`beside`) and
  an answer the wording does not fix (STYLE 6.2). Each bucket call (one per
  line of `--calls`) needs 3 or more distinct program shapes
  (`api_surface.program_shape`) among the passing drafts that call it, or a
  row `call<TAB>reason` in `--drops`. The no-op test unwraps the draft's
  `call` only.
- `family`: the Python ```record blocks of family files; type and read come
  from the record's lane block (`lane_spec.outcome_typing`), as the lint
  reads them.
- `admission`: the admitted Python rows of admission dirs (`question`,
  `guess`, `body`, `type`, `read`).
- `items`: programs with their questions from any source, one JSON object
  per line: `{"tag", "question", "answer", "program", "type", "read",
  "wording", "stdout"}` (`read`, `wording`, `stdout` optional). An op
  emitter's output on its parity inputs (Spec 03 T-309) comes in this way:
  `stdout` is the op's `reference` print, so the run must print exactly it,
  and `answer` is that print too (the parked-answer check reads it).
  In these three modes the no-op test unwraps every `sympy.`/`math.`/
  `itertools.`/`fractions.` call of the program (NOOP_EXEMPT excepted).

Checks, each a FAIL unless marked:
- STYLE 4.2 imports equal the modules the body uses; 4.3 no statement loop,
  `if`, `def`, `lambda`, `try`, `with`; no float literal; exactly one print;
  the canonical print (4.1).
- Dead arithmetic `x * 0`, `x * 1`, `x + 0`, `x - 0`, `x ** 1`, `x // 1`,
  `x / 1` (the 0 or 1 a literal, or `sympy.Integer`/`sympy.Rational`/
  `Fraction` of one): a FAIL when the 0 or 1 is not a question number.
  When it is one:
  - **No-op literal** (N-45, `noop_literal`): an identity step (`* 1`,
    `0 +`, `- 0`, `** 1`, `// 1`, `/ 1`) or a power of 1 (`1 ** k`) is a
    FAIL unless the question writes that same step (`10^{1}`, `1x`, `+ 0`,
    `\\cdot 1`, `/1`, `1^k`): the
    question's `≡ 0` or `= 1` substituted into a general form
    (`math.gcd(0 + 63, 0 + 75)`, `sympy.mod_inverse(99, 25) * 1 % 25`) is not
    the question's operation. A step the question writes is a REVIEW line.
  - A product with the question's 0 (`6 * 0`, the Vieta product of a
    root 0) is the same N-45 FAIL: the value no longer depends on the other
    factor. A question that writes the product (`3 \\cdot 0`) keeps it as a
    REVIEW line.
- **Floor of a signed product** (N-43, `neg_floor`): `a * b // c` where a
  factor of the product is negative by its form (`(-1) ** k`, `-x`, a
  negative literal): `//` binds as tightly as `*` and applies after the
  sign, so a negative term floors toward minus infinity
  (`(-1) ** (r + 1) * n // m`). Divide first: `(-1) ** (r + 1) * (n // m)`.
  A bare `-a // b` is not flagged (its floor can be the question's).
- The program exits 0 without stderr and prints the answer by the typed
  comparator (`same`), in the answer's form (`same_form`, L95); an item with
  `stdout` must print exactly that text.
- **Dead literal binding** (N-7): a name bound to literals alone and never
  read (`degree, factored_power = (3, 2)`).
- **Parked answer** (N-6): an integer literal (0, 1, 2 excepted) that the
  answer has and the question has not (a question that writes `%` or
  `percent` states 100).
- **No-op call** (N-5): the program with every `f(x, ...)` of a call `f`
  replaced by `x` prints the same (not inside a comparison or boolean test,
  and only when `x` holds a name or a call). A timeout or an error without
  the call means the call does work.
- UNGROUNDED (a report, not a FAIL): a question number that is not in the
  program and not a lane `wording:` number (L30 is the gate).

Exit status: 1 when any FAIL (or, in `drafts`, any call below 3 shapes
without a drop row), else 0. `--json` also writes one line per finding
(`tag`, `check`, `level`, `msg`).
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_data.tool_records import api_surface as AS  # noqa: E402
from olympiad_data.tool_records import comparator as C  # noqa: E402
from olympiad_data.tool_records.canon_printer import canonical_python  # noqa: E402

MODULE_ROOTS = ("sympy.", "math.", "itertools.", "fractions.")
# Calls the all-calls no-op test (family, admission) does not unwrap, with the reason.
NOOP_EXEMPT = {
    "sympy.Eq": "root CLAUDE.md: `sympy.solve(sympy.Eq(lhs, rhs), x)` is the canonical equation form, "
                "also when rhs is 0 and `solve(lhs, x)` would print the same",
}
STATEMENT_FORMS = (ast.For, ast.While, ast.If, ast.FunctionDef, ast.Lambda, ast.Try, ast.With)


@dataclass
class Item:
    """One program to check, with the question and answer it must match."""

    tag: str
    question: str
    answer: str
    program: str
    typ: str
    read: str | None = None
    want: str | None = None  # drafts: the bucket call the program must use, and the only call unwrapped
    wording: frozenset = frozenset()  # question numbers the lane declares as wording (not grounded)
    stdout: str | None = None  # items: the exact stdout the program must print (an op's reference print)


@dataclass(frozen=True)
class Finding:
    tag: str
    check: str  # imports, statement, float, print, canonical, dead_arith, noop_literal, neg_floor, calls_want,
    #             run, value, form, dead_binding, parked_answer, noop, ungrounded
    level: str  # "fail", "review" or "ungrounded"
    msg: str


# ---------------------------------------------------------------- numbers of a text

NUM_RE = r"(?<![A-Za-z\d.])(?:\d{1,3}(?:,\d{3})+(?!\d|,\d)|\d+)(?:\.\d+)?"  # `H_6` states 6; `[3,4,9]` is three numbers


def _split_lists(text: str) -> str:
    """Inside `[...]` and `{...}` a comma separates items, never thousands (`Ω=[100,200,300]`).
    A LaTeX argument is not a list: `\\pmod{1,000}` and `^{1,000}` hold the one number 1,000, so a
    brace group after a command or `^`/`_` is unwrapped first."""
    text = re.sub(r"(?:\\[A-Za-z]+|[\^_])\{([^{}]*)\}", lambda m: " " + m.group(1) + " ", text)
    return re.sub(r"[\[{][^\]}]*[\]}]", lambda m: m.group(0).replace(",", " , "), text)


def text_numbers(text: str) -> set:
    """Numbers of a text as digit strings: `1,476` is one number, `[3,4,9]` is three."""
    return {n.replace(",", "") for n in re.findall(NUM_RE, _split_lists(text))}


# ---------------------------------------------------------------- static checks

def called(prog: str) -> set:
    """Manifest names the program uses (`api_surface.uses`, the extractor of
    L94 and api_coverage), builtins also by bare name."""
    out = set()
    for u in AS.uses(prog):
        out.add(u.name)
        if u.kind == "builtin":
            out.add(u.name.split(".", 1)[1])
    return out


def import_problem(tree: ast.AST) -> str | None:
    imps = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | \
           {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    need = {m for m in ("sympy", "math", "itertools") if m in used} | ({"fractions"} if "Fraction" in used else set())
    if imps != need:
        return f"imports {sorted(imps)} but the body uses {sorted(need)} (STYLE 4.2)"
    return None


# The no-op steps (N-45) and how a question writes one: one home, shared with the compiler, which folds them out
# of every op program (`tool_records.noop_steps`). What this checker still finds is a raw template's step or a
# product with 0, which the compiler does not fold (the other factor would stop reaching the program).
from olympiad_data.tool_records.noop_steps import dead_steps, question_writes_step, unit_literal  # noqa: E402,F401


def _negative_by_form(node: ast.AST) -> bool:
    """A factor that is negative by how it is written: `-x`, a negative literal, `(-1) ** k`."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return True
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value < 0
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
        return _negative_by_form(node.left)
    return False


def _product_factors(node: ast.AST) -> list:
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        return _product_factors(node.left) + _product_factors(node.right)
    return [node]


def neg_floor(tree: ast.AST) -> list:
    """Each `a * b // c` whose dividend is a product with a factor negative by its form (N-43): `//` applies after
    the sign, so the term floors toward minus infinity (`(-1) ** (r + 1) * n // m`, not `(-1) ** (r + 1) * (n // m)`)."""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.FloorDiv) \
                and isinstance(n.left, ast.BinOp) and isinstance(n.left.op, ast.Mult) \
                and any(_negative_by_form(f) for f in _product_factors(n.left)):
            out.append(ast.unparse(n))
    return out


def dead_bindings(tree: ast.AST) -> list:
    """Names bound to literals alone (no name, no call in the value) and never
    read: `degree, factored_power = (3, 2)` parks a question number where
    grounding sees it. An unused part of a call's result
    (`g, num, den = sympy.cofactors(...)`) is ordinary unpacking and passes."""
    loaded = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    out = set()
    for a in ast.walk(tree):
        if isinstance(a, ast.Assign) and not any(isinstance(m, (ast.Call, ast.Name)) for m in ast.walk(a.value)):
            for t in a.targets:
                out |= {m.id for m in ast.walk(t) if isinstance(m, ast.Name)} - loaded - {"_"}
    return sorted(out)


_PERCENT = re.compile(r"%|\\%|\bper ?cent")


def stated_numbers(question: str) -> set:
    """The numbers a question states: its written numbers, and 100 when it writes a percent (`23%` is 23/100, so a
    program's `/ 100` and an answer's `/100` come from the question's notation, not from the answer)."""
    return text_numbers(question) | ({"100"} if _PERCENT.search(question) else set())


def parked_answer(tree: ast.AST, question: str, answer: str) -> list:
    """Integer literals of the program that the answer has and the question has not (0, 1, 2 excepted)."""
    lits = {str(abs(n.value)) for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, int)
            and not isinstance(n.value, bool)}
    return sorted(lits & text_numbers(answer) - stated_numbers(question) - {"0", "1", "2"}, key=int)


def static_findings(item: Item) -> list:
    """Every static finding of one program. A FAIL here means the program is
    not run (fail closed, as the lint does)."""
    f, tag = [], item.tag
    try:
        tree = ast.parse(item.program)
    except SyntaxError as exc:
        return [Finding(tag, "syntax", "fail", f"does not parse: {exc}")]
    p = import_problem(tree)
    if p:
        f.append(Finding(tag, "imports", "fail", p))
    bad = sorted({type(n).__name__ for n in ast.walk(tree) if isinstance(n, STATEMENT_FORMS)})
    if bad:
        f.append(Finding(tag, "statement", "fail", f"statement forms {bad} (STYLE 4.3)"))
    if any(isinstance(n, ast.Constant) and isinstance(n.value, float) for n in ast.walk(tree)):
        f.append(Finding(tag, "float", "fail", "float literal (STYLE 4.3)"))
    prints = sum(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print" for n in ast.walk(tree))
    if prints != 1:
        f.append(Finding(tag, "print", "fail", f"{prints} print calls, not exactly one (STYLE 4.4)"))
    canon = canonical_python(item.program)
    if canon != item.program:
        f.append(Finding(tag, "canonical", "fail", f"not the canonical print (STYLE 4.1): {canon!r}"))
    qn = text_numbers(item.question)
    for node, lit, op, side, noop in dead_steps(tree):
        expr = ast.unparse(node)
        if lit not in qn:
            f.append(Finding(tag, "dead_arith", "fail", f"dead arithmetic `{expr}` with a {lit} the question does not state"))
        elif not question_writes_step(item.question, op, lit, side):
            what = "does nothing" if noop else "no longer depends on its other factor"
            f.append(Finding(tag, "noop_literal", "fail",
                             f"`{expr}` {what}: the question's {lit} is substituted into a general form, and the "
                             f"question writes no such step (N-45); bind it to its letter or drop the step; "
                             f"q={item.question[:90]!r}"))
        else:
            f.append(Finding(tag, "dead_arith", "review",
                             f"`{expr}` uses the question's own {lit}; keep it only if it is the question's operation, "
                             f"not a representative or a number parked to pass grounding; q={item.question[:90]!r}"))
    for expr in neg_floor(tree):
        f.append(Finding(tag, "neg_floor", "fail",
                         f"`{expr}` floors a signed product: `//` applies after the sign, so a negative term floors "
                         f"toward minus infinity (N-43); divide first"))
    dead = dead_bindings(tree)
    if dead:
        f.append(Finding(tag, "dead_binding", "fail",
                         f"names bound and never read {dead} (a number parked in a dead name is not grounding)"))
    parked = parked_answer(tree, item.question, item.answer)
    if parked:
        f.append(Finding(tag, "parked_answer", "fail",
                         f"literals {parked} are in the answer but not the question (the program states the answer)"))
    if item.want is not None and item.want not in called(item.program):
        f.append(Finding(tag, "calls_want", "fail", f"program does not call {item.want}"))
    lack = sorted(qn - set(re.findall(r"\d+", item.program)) - set(item.wording), key=lambda s: (len(s), s))
    if lack:
        f.append(Finding(tag, "ungrounded", "ungrounded", f"question numbers {lack} not in the program; q={item.question[:100]!r}"))
    return f


# ---------------------------------------------------------------- the no-op test

class _Unwrap(ast.NodeTransformer):
    """Replace `want(x, ...)` by `x` where the call is a transform whose value
    reaches the print: not inside a test (a verdict can come out the same by
    chance) and with a first argument that is not a plain number."""

    def __init__(self, want: str) -> None:
        self.want, self.hit = want, 0

    def visit_Compare(self, node):
        return node

    def visit_BoolOp(self, node):
        return node

    def visit_IfExp(self, node):
        node.body, node.orelse = self.visit(node.body), self.visit(node.orelse)
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        a0 = node.args[0] if node.args else None
        if a0 is not None and self.want in called(ast.unparse(node.func) + "()") and not isinstance(a0, ast.Starred) \
                and any(isinstance(m, (ast.Name, ast.Call)) for m in ast.walk(a0)):
            self.hit += 1
            return a0
        return node


def unwrapped(prog: str, want: str) -> str | None:
    """The program with every unwrappable `want(x, ...)` replaced by `x`, or
    None when `want` is not a module call or no call of it can be unwrapped."""
    if not want.startswith(MODULE_ROOTS):
        return None
    u = _Unwrap(want)
    tree = u.visit(ast.parse(prog))
    if not u.hit:
        return None
    return ast.unparse(ast.fix_missing_locations(tree))


def noop_candidates(prog: str, want: str | None) -> list:
    """(call, program without it) for each call the no-op test tries: the
    draft's `want`, or every module call of the program outside NOOP_EXEMPT."""
    if want is not None:
        names = [want]
    else:
        names = sorted({u.name for u in AS.uses(prog) if u.kind == "module" and u.call
                        and u.name.startswith(MODULE_ROOTS) and u.name not in NOOP_EXEMPT})
    out = []
    for n in names:
        alt = unwrapped(prog, n)
        if alt is not None:
            out.append((n, alt))
    return out


# ---------------------------------------------------------------- running

def check_items(items: list, workers: int = 2) -> list:
    """Every finding of every item: static checks, then one sandbox run of
    each statically clean program, then the no-op runs of each program that
    printed the answer in its form."""
    from olympiad_data.tool_records.pyexec import PyExecutor

    findings, runnable = [], []
    for it in items:
        st = static_findings(it)
        findings += st
        if not any(x.level == "fail" for x in st):
            runnable.append(it)
    with PyExecutor(workers) as ex:
        progs = sorted({it.program for it in runnable})
        first = dict(zip(progs, ex.run_many(progs)))
        noop_jobs = []  # (item, call, alt program)
        for it in runnable:
            r = first[it.program]
            if r.rc != 0:
                findings.append(Finding(it.tag, "run", "fail", f"exit {r.rc}: {(r.exc or r.err).strip().splitlines()[-1] if (r.exc or r.err).strip() else ''}"))
                continue
            if r.err.strip():
                findings.append(Finding(it.tag, "run", "fail", f"wrote to stderr (STYLE 4.4): {r.err.strip().splitlines()[-1][:120]}"))
                continue
            if it.stdout is not None:
                if r.out != it.stdout:
                    findings.append(Finding(it.tag, "value", "fail", f"printed {r.out!r}, expected {it.stdout!r}"))
                    continue
                noop_jobs += [(it, call, alt) for call, alt in noop_candidates(it.program, it.want)]
                continue
            try:
                g = C.read_guess(C.to_render_minus(it.answer), it.typ, it.read)
                o = C.read_stdout(r.out, it.typ)
            except C.ValueError_ as exc:
                findings.append(Finding(it.tag, "value", "fail", f"unreadable under type {it.typ}: {exc}"))
                continue
            if not C.same(g, o, it.typ):
                findings.append(Finding(it.tag, "value", "fail", f"printed {r.out.strip()!r}, answer {it.answer!r}"))
                continue
            if not C.same_form(g, o, it.typ):
                findings.append(Finding(it.tag, "form", "fail", f"printed {r.out.strip()!r} is the answer {it.answer!r} in another form (L95)"))
                continue
            noop_jobs += [(it, call, alt) for call, alt in noop_candidates(it.program, it.want)]
        alts = sorted({j[2] for j in noop_jobs})
        alt_res = dict(zip(alts, ex.run_many(alts)))
    for it, call, alt in noop_jobs:
        r = alt_res[alt]
        # rc "timeout": without the call the program does not finish (`islice(count(1), k)`), so the call does work
        if r.rc == 0 and not r.err and r.out == first[it.program].out:
            findings.append(Finding(it.tag, "noop", "fail",
                                    f"{call} does nothing here: the program without it prints the same {r.out.strip()[:60]!r}"))
    return findings


# ---------------------------------------------------------------- sources

def _wording(fam, stage: str, lane: str) -> frozenset:
    block = fam.blocks.get((stage, lane), {}).get("python")
    return frozenset(block.wording()) if block is not None else frozenset()


def family_items(paths: list) -> list:
    from olympiad_data.tool_records import family as F
    from olympiad_data.tool_records import lane_spec as LS

    fam = F.load_family()
    items = []
    wanted = {Path(p).resolve() for p in paths}
    for ex in fam.exemplars:
        if ex.tool != "python" or Path(ex.path).resolve() not in wanted:
            continue
        lane = fam.blocks.get((ex.stage, ex.lane), {}).get("python")
        if lane is None:
            raise SystemExit(f"{ex.path}:{ex.line}: record {ex.stage} {ex.lane} has no Python lane block")
        typ, read = LS.outcome_typing(lane, LS.outcome_of(lane, ex.guess), ex.guess)
        items.append(Item(f"{Path(ex.path).name}:{ex.line} {ex.stage}/{ex.lane}/s{ex.seed}", ex.question, ex.guess,
                          ex.body, typ, read, wording=_wording(fam, ex.stage, ex.lane)))
    missing = wanted - {Path(ex.path).resolve() for ex in fam.exemplars}
    if missing:
        raise SystemExit(f"no records read from {sorted(map(str, missing))} (not a family file, or no record blocks)")
    return items


def admission_items(dirs: list, stages: set | None, sample: int, shuffle_seed: int) -> list:
    from olympiad_data.tool_records import family as F

    fam = F.load_family()
    rows = []
    for d in dirs:
        d = Path(d)
        adm = d / "admitted" if (d / "admitted").is_dir() else d
        files = sorted(adm.glob("*.jsonl"), key=str)
        if not files:
            raise SystemExit(f"no admitted/*.jsonl under {d}")
        for fp in files:
            with open(fp) as fh:
                for ln in fh:
                    if ln.strip():
                        r = json.loads(ln)
                        if r["tool"] == "python" and (not stages or r["stage"] in stages):
                            rows.append(r)
    if sample:
        random.Random(shuffle_seed).shuffle(rows)
        rows = rows[:sample]
    return [Item(f"{r['stage']}/{r['lane']}/s{r['seed']}", r["question"], r["guess"], r["body"], r["type"], r.get("read"),
                 wording=_wording(fam, r["stage"], r["lane"])) for r in rows]


ITEM_KEYS = {"tag", "question", "answer", "program", "type"}


def items_from_jsonl(path: str) -> list:
    """Items from a JSON-lines file (the `items` mode): each row has ITEM_KEYS and may have `read`, `wording`
    (a list of question numbers the lane declares as wording) and `stdout` (the exact print)."""
    items = []
    with open(path) as fh:
        for i, ln in enumerate(fh, 1):
            if not ln.strip():
                continue
            r = json.loads(ln)
            missing = ITEM_KEYS - set(r)
            if missing:
                raise SystemExit(f"{path}:{i}: item without {sorted(missing)}")
            items.append(Item(r["tag"], r["question"], r["answer"], r["program"], r["type"], r.get("read"),
                              wording=frozenset(str(w) for w in r.get("wording", ())), stdout=r.get("stdout")))
    tags = collections.Counter(it.tag for it in items)
    dup = [t for t, n in tags.items() if n > 1]
    if dup:
        raise SystemExit(f"{path}: tags must be unique (findings are keyed by tag): {dup[:3]}")
    return items


# ---------------------------------------------------------------- drafts mode

def draft_items(drafts: list) -> tuple:
    """(items, early findings): each draft as an Item with the question and
    answer of its training-path draw (non-sibling) or its own (sibling)."""
    items, early = [], []
    drawer = fam = None
    const_cache: dict = {}
    for i, d in enumerate(drafts):
        tag = f"#{i} {d.get('call')} {d.get('stage')}/{d.get('lane')}/s{d.get('seed')}"
        if d.get("wording") and not d.get("wording_reason"):
            early.append(Finding(tag, "wording", "fail", "wording numbers without a wording_reason"))
            continue
        if d.get("sibling"):
            q, a = d["question"], d["answer"]
        else:
            if drawer is None:
                from olympiad_data.tool_records.draw import Drawer
                from olympiad_data.tool_records.family import load_family

                drawer, fam = Drawer(), load_family()
            dr = drawer.draw_lane(str(d["stage"]), d["lane"], int(d["seed"]))
            if dr is None:
                early.append(Finding(tag, "host", "fail", "no draw of that lane at that seed"))
                continue
            q, a = dr.question, dr.answer
            hp = host_problem(drawer, fam, const_cache, str(d["stage"]), d["lane"])
            if hp:
                early.append(Finding(tag, "host", "fail", hp))
                continue
            if d.get("answer") and d["answer"] != a:
                early.append(Finding(tag, "host", "fail", f"stated answer {d['answer']!r} differs from the draw's {a!r}"))
                continue
        items.append(Item(tag, q, a, d["program"], d["type"], d.get("read"), want=d["call"],
                          wording=frozenset(str(w) for w in d.get("wording", []))))
    return items, early


def host_problem(drawer, fam, cache: dict, stage: str, lane: str) -> str | None:
    """Why a (stage, lane) cannot host a Python draft, or None: its coverage
    row rules Python out, or its answer is constant on seeds 1-30 and no other
    lane of the stage shares its question template with another answer."""
    from olympiad_data.tool_records import lane_spec as LS

    py = fam.coverage_rows.get((stage, lane), {}).get("python")
    if py is not None and py.status in ("none", "beside"):
        return f"host lane is `{py.status}` for python in {py.path.name}: {py.note[:90]}"
    if (stage, lane) not in cache:
        mine, others, answers = set(), collections.defaultdict(set), set()
        for sd in range(1, 31):
            for dd in drawer.draws_at(stage, sd):
                k = LS.template_key(dd.template)
                if dd.lane == lane:
                    answers.add(dd.answer)
                    mine.add(k)
                else:
                    others[k].add(dd.answer)
        cache[(stage, lane)] = (answers, mine, others)
    answers, mine, others = cache[(stage, lane)]
    if len(answers) == 1:
        (only,) = answers
        if not [k for k in mine if others.get(k, set()) - {only}]:
            return (f"host lane answers {only!r} on every draw of seeds 1-30 and no other lane of the stage shares its "
                    f"question template with another answer, so the wording fixes the answer (STYLE 6.2)")
    return None


def read_lines(path: str | None) -> list:
    return [ln.rstrip("\n") for ln in open(path)] if path else []


# ---------------------------------------------------------------- report

def report(items: list, findings: list, mode: str) -> tuple:
    """(text, number of failing items)."""
    failed = collections.OrderedDict()
    for f in findings:
        if f.level == "fail":
            failed.setdefault(f.tag, []).append(f)
    n_items = len(items) + len({f.tag for f in findings if f.check in ("host", "wording")})
    out = [f"{'DRAFTS' if mode == 'drafts' else 'PROGRAMS'} {n_items} ok {n_items - len(failed)} fail {len(failed)}"]
    for tag, fs in failed.items():
        out += [f"FAIL {tag}: [{f.check}] {f.msg}" for f in fs]
    return out, len(failed)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    d = sub.add_parser("drafts")
    d.add_argument("drafts")
    d.add_argument("--calls", help="bucket calls, one per line")
    d.add_argument("--drops", help="call<TAB>reason rows")
    fm = sub.add_parser("family")
    fm.add_argument("files", nargs="+")
    ad = sub.add_parser("admission")
    ad.add_argument("dirs", nargs="+")
    ad.add_argument("--stages", default="")
    ad.add_argument("--sample", type=int, default=0)
    ad.add_argument("--shuffle-seed", type=int, default=0)
    it = sub.add_parser("items")
    it.add_argument("items")
    for p in (d, fm, ad, it):
        p.add_argument("--workers", type=int, default=2)
        p.add_argument("--json", help="also write every finding as one JSON line (tag, check, level, msg)")
    args = ap.parse_args(argv)

    early = []
    if args.mode == "drafts":
        drafts = [json.loads(ln) for ln in open(args.drafts) if ln.strip()]
        items, early = draft_items(drafts)
    elif args.mode == "family":
        items = family_items(args.files)
    elif args.mode == "items":
        items = items_from_jsonl(args.items)
    else:
        items = admission_items(args.dirs, set(args.stages.split(",")) if args.stages else None, args.sample, args.shuffle_seed)
    findings = early + check_items(items, args.workers)
    if args.json:
        with open(args.json, "w") as fh:
            for f in findings:
                fh.write(json.dumps({"tag": f.tag, "check": f.check, "level": f.level, "msg": f.msg}, ensure_ascii=False) + "\n")
    lines, n_fail = report(items, findings, args.mode)
    below = []
    if args.mode == "drafts":
        failed = {f.tag for f in findings if f.level == "fail"}
        shapes = collections.defaultdict(set)
        for it in items:
            if it.tag not in failed:
                shapes[it.want].add(AS.program_shape(it.program))
        calls = [c.strip() for c in read_lines(args.calls) if c.strip()]
        drops = {}
        for row in read_lines(args.drops):
            if row.strip():
                k, _, why = row.partition("\t")
                drops[k.strip()] = why.strip()
        for c in calls:
            lines.append(f"CALL {c} shapes {len(shapes.get(c, ()))}" + (f" DROP {drops[c]}" if c in drops else ""))
        below = [c for c in calls if len(shapes.get(c, ())) < 3 and c not in drops]
        lines.append(f"BELOW3 {len(below)} " + " ".join(below))
    ung = [f for f in findings if f.level == "ungrounded"]
    rev = [f for f in findings if f.level == "review"]
    lines += [f"UNGROUNDED {f.tag}: {f.msg}" for f in ung] + [f"UNGROUNDED_COUNT {len(ung)}"]
    lines += [f"REVIEW {f.tag}: {f.msg}" for f in rev] + [f"REVIEW_COUNT {len(rev)}"]
    print("\n".join(lines))
    return 1 if n_fail or below else 0


if __name__ == "__main__":
    sys.exit(main())
