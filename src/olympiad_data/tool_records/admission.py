"""Admission: curriculum draws -> admitted tool records, with reject codes.

Commands:

    admit  emit, run once and admit records for a seed range; write
           <out>/admitted/<stage>.jsonl, <out>/rejects.jsonl, <out>/manifest.json
           (per band and per lane counts, Lean slot time) and the exemplar
           byte-match report <out>/exemplars.json.
    bind   DRAFTING TOOL: infer slot bindings by execution (Python) or from
           exemplars (Lean) over a seed range and write them to a lock file
           of your choice, to draft `bind:` lines for a lane block. Admission
           never reads it: the lane block's `bind:` lines are the contract.
    proofs DRAFTING TOOL: derive `proof:` lines of Lean lane blocks from
           their exemplars (`lean_proofs`). Admission never reads the output.

    ./.venv/bin/python -m olympiad_data.tool_records.admission admit --bands 2-71 --seeds 1-400 --tools python,lean --out DIR

The pipeline (Spec 02 §6.5 as amended by the Agent Note
`2026-09-26-tool-record-emitter-and-admission.md`, archived; current: `2026-09-29-tool-program-op-compiler.md`): draw (every generator of
the stage at every seed, STYLE §6.5; an outcome is keyed (stage, lane, seed))
-> lane block and
coverage status (v2.4: a dual lane's draw key picks its tool, `lane_spec.DrawKey`)
-> `exclude:` / `degenerate:` -> the lane block's fill (v2.4: the draw key
picks a bind line's program variant)
(`bind:`, template, holes, `proof:`; STYLE v2.2) and static checks -> phrase
and position by seed -> run once (Python executor, or batched Lean with `u`,
the refutations and the non-vacuity witness) -> typed comparator -> the
response (Spec 03 §3.1: a Python row's `response` is its body's exact stdout,
final newline removed, and must render in the tool-record shape; the question
is the draw's, and a dual lane's ends with its tool's identifier line, T-012)
-> token count -> collision gate -> manifest. Every draw ends admitted or rejected with
exactly one code. A tool that did not run (executor death, Lean host down)
aborts the job; it is never a rejection.

Two pool rules sit in the gate, before any emission (maintainer 2026-11-06, D-83;
`docs/specs/03-tool-program-compiler/pool-T609.md`, "Pool rules"):

* `stage_untrained` (ruling 5): a stage no production schedule trains
  (`phase_compose.production_trained_stages`, derived from the composer: the
  deprecated parents 50.2, 50.3, 51.2, 51.3, 51.5 and any other) is held out,
  so the pool equals what is trained.
* `instance_floor` (ruling 1): a lane whose gate-passing draws of seeds 1-400
  hold fewer than `instances.INSTANCE_FLOOR` distinct instances
  (`instances.instance_key`) is held out. The count does not depend on the
  run's `--seeds`; `--instance-floor 0` turns the rule off.

The W-ADM rules run over the admitted rows after the collision gate
(`apply_pool_rules`, `pool_rules`): `over_model_context` and `duplicate_row`
remove rows (each with one code); `one_step_response`, `body_cap` and
`distinct_share_floor` are off unless their flag is given; the weight rules
`hypothesis_restated` and `one_outcome` write `weight_spans`/`weight_rule` on
Lean rows; every kept row gets `instance` and its held-out `split_key`.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormatConfig, response_of_stdout, tool_question  # noqa: E402
from olympiad_data.datasets.sample_draw import DrawKeyCollision, check_draw_keys  # noqa: E402
from olympiad_data.tool_records import binding as B  # noqa: E402
from olympiad_data.tool_records import comparator as C  # noqa: E402
from olympiad_data.tool_records import emit as E  # noqa: E402
from olympiad_data.tool_records import family as F  # noqa: E402
from olympiad_data.tool_records import instances as I  # noqa: E402
from olympiad_data.tool_records import lane_spec as LS  # noqa: E402
from olympiad_data.tool_records import pool_rules as PR  # noqa: E402
from olympiad_data.tool_records.ops import compile as OC  # noqa: E402
from olympiad_data.tool_records.ops import lean as LL  # noqa: E402

TOKEN_SOFT_CAP = 512


def style_version() -> str:
    m = re.search(r"version (\d+(?:\.\d+)*)", F.STYLE.read_text()[:600])
    return m.group(1) if m else "unknown"


def stage_band(stage: str) -> int:
    return int(stage.split(".")[0])


def stage_sort_key(stage: str) -> tuple:
    return tuple(int(p) for p in stage.split("."))


def parse_range(text: str) -> tuple:
    a, _, b = text.partition("-")
    return int(a), int(b or a)


# ---------------------------------------------------------------- context

@dataclass
class Context:
    fam: F.Family
    drawer: object
    lanes: dict  # (stage, lane) -> {tool: Lane}, restricted to the selection and the run's tools
    tools: frozenset = frozenset({"python", "lean"})  # the run's `--tools`
    untrained: frozenset = frozenset()  # stages no production schedule trains (`stage_untrained`, ruling 5)
    floor: int = 0  # `instance_floor` (ruling 1): a lane with fewer distinct instances is held out; 0 = off
    instances: dict = field(default_factory=dict)  # (stage, lane) -> distinct instances over FLOOR_SEEDS

    def status(self, stage: str, lane: str, tool: str) -> str | None:
        row = self.fam.coverage_rows.get((stage, lane), {}).get(tool)
        return row.status if row else None

    def stages(self) -> list:
        return sorted({s for s, _ in self.lanes}, key=stage_sort_key)


def trained_stages() -> frozenset:
    """The stages some production schedule trains (`phase_compose.production_trained_stages` over the repo's
    `configs/`): admission holds every other stage out (`stage_untrained`)."""
    from olympiad_data.curriculum.phase_compose import production_trained_stages

    return production_trained_stages(F.REPO / "configs")


def build_context(bands: tuple, tools: set, difficulty: float, files: list | None = None, drawer=None) -> Context:
    """The run's context, with both pool rules off (`floor` 0, no `untrained` stage): `cmd_admit` sets them, so
    the drafting tools and direct callers see every lane."""
    from olympiad_data.tool_records.draw import Drawer

    fam = F.load_family(files)
    lanes = {}
    for (stage, lane), by_tool in fam.blocks.items():
        if not bands[0] <= stage_band(stage) <= bands[1]:
            continue
        kept = {t: b for t, b in by_tool.items() if t in tools}
        if kept:
            lanes[(stage, lane)] = kept
    ctx = Context(fam, drawer or Drawer(difficulty), lanes, frozenset(tools))
    bad = []
    for (stage, lane), by_tool in sorted(lanes.items()):
        for tool, block in sorted(by_tool.items()):
            if ctx.status(stage, lane, tool) != "record":
                continue  # `gate` rejects the lane by status before any predicate runs (B-1: `beside`)
            for key in ("exclude", "degenerate"):
                for src in block.list(key):
                    try:
                        LS.compile_predicate(src)
                    except LS.PredicateError as exc:
                        bad.append(f"{stage} {lane} {tool} {key}: {src!r}: {exc}")
    if bad:  # a predicate that cannot compile would stop the run mid-way; name every one up front
        raise LS.PredicateError(f"{len(bad)} lane predicate(s) do not compile:\n" + "\n".join(bad))
    return ctx


def predicate_hit(block, draw) -> str | None:
    """The reject code of the first lane predicate that fires (STYLE.md §6.4)."""
    for key, code in (("exclude", "template_excluded"), ("degenerate", "degenerate_instance")):
        for src in block.list(key):
            if LS.compile_predicate(src)(draw.question, draw.answer):
                return code
    return None


def draw_key(ctx: Context, draw) -> LS.DrawKey:
    """The draw's key; `dual` when its lane has a Lean and a Python block."""
    return LS.DrawKey(draw.stage, draw.lane, draw.seed, ctx.fam.is_dual(draw.stage, draw.lane))


# The pool rules' reject codes: maintainer rulings 5 and 1 (in the gate), then the W-ADM rules over the admitted pool
# (`pool_rules.REMOVAL_CODES`, after the collision gate).
POOL_RULE_CODES = ("stage_untrained", "instance_floor") + PR.REMOVAL_CODES


def gate(ctx: Context, draw) -> tuple:
    """Steps 2-3: (block, None) when the draw may be emitted, else (block or
    None, reject code): `gate_lane`, then the instance floor. A draw the lane
    lets through is held out `instance_floor` when its lane holds fewer than
    `ctx.floor` distinct instances over `instances.FLOOR_SEEDS`
    (`ctx.instances`, filled by `count_instances` before the stage's draws are
    gated; a lane with no draw at those seeds counts 0)."""
    block, code = gate_lane(ctx, draw)
    if code is None and ctx.floor > 0 and ctx.instances.get((draw.stage, draw.lane), 0) < ctx.floor:
        return block, "instance_floor"
    return block, code


def gate_lane(ctx: Context, draw) -> tuple:
    """The gate without the instance floor: (block, None) when the lane lets
    the draw through, else (block or None, reject code). A stage no
    production schedule trains rejects `stage_untrained` first, whatever its
    lanes declare (ruling 5). A lane with no lane block rejects with its declared
    coverage status (`none` lanes have no block, L67); `no_lane_block` is a
    lane no coverage row declares, or a `record` row with no block: a
    coverage hole (for example a generator the family files have not seen,
    STYLE §6.5). v2.4 (K2): a dual lane's block is the one of the tool its
    draw key picks (`DrawKey.tool`), whatever the run's tools; a picked tool
    the run does not admit rejects `tool_not_in_run`, and so does any block
    whose tool is not in `--tools`."""
    key = (draw.stage, draw.lane)
    by_tool = ctx.fam.blocks.get(key, {})
    if draw.stage in ctx.untrained:
        block = None
        if by_tool:
            block = by_tool[draw_key(ctx, draw).tool() if len(by_tool) == 2 else next(iter(by_tool))]
        return block, "stage_untrained"
    if not by_tool:
        statuses = {r.status for r in ctx.fam.coverage_rows.get(key, {}).values()}
        status = statuses.pop() if len(statuses) == 1 else None
        return None, f"status_{status}" if status in ("none", "beside") else "no_lane_block"
    tool = draw_key(ctx, draw).tool() if len(by_tool) == 2 else next(iter(by_tool))
    block = by_tool[tool]
    status = ctx.status(draw.stage, draw.lane, tool)
    if status != "record":
        return block, f"status_{status or 'missing'}"
    if tool not in F.band_tools(draw.stage):
        return block, "tool_not_allowed"
    if tool not in ctx.tools:
        return block, "tool_not_in_run"
    return block, predicate_hit(block, draw)


def count_instances(ctx: Context, draws) -> None:
    """Set `ctx.instances[(stage, lane)]` to the number of distinct instances
    (`Draw.instance`) among `draws` whose seed is in `instances.FLOOR_SEEDS`
    and that `gate_lane` lets through, for every lane the draws name (0 for a
    lane none of whose draws gets through). Call it with every draw of a stage
    at every floor seed and every generator."""
    lo, hi = I.FLOOR_SEEDS
    seen: dict = {}
    for d in draws:
        if not lo <= d.seed <= hi:
            continue
        lane = seen.setdefault((d.stage, d.lane), set())
        if gate_lane(ctx, d)[1] is None:
            lane.add(d.instance)
    for key, insts in seen.items():
        ctx.instances[key] = len(insts)


# ---------------------------------------------------------------- bind (drafting tool)

def drafting_typing(block) -> tuple | None:
    """(type, read) of a block's value outcome, from the block's own
    `type:`/`read:` (STYLE v2.2)."""
    t = LS.outcome_typing(block, LS.VALUE_OUTCOME)
    return t if t[0] is not None else None


def drafting_holes(block, ex) -> list:
    """The holes of a Lean exemplar, derived from its guess like a record's."""
    try:
        return LS.derive_holes(block, ex.guess)
    except LS.FillError:
        return []


def cmd_bind(args) -> int:
    from olympiad_data.tool_records.pyexec import PyExecutor

    bands, seeds = parse_range(args.bands), parse_range(args.seeds)
    ctx = build_context(bands, {"python", "lean"}, args.difficulty)
    lock = B.Lock.load(args.lock) if Path(args.lock).exists() and not args.fresh else B.Lock()
    keyed: dict = {}
    gen_digest = {}
    t0 = time.time()
    for stage in ctx.stages():
        gen_digest[stage] = ctx.drawer.generator_digest(stage)
        for seed in range(seeds[0], seeds[1] + 1):
            for d in ctx.drawer.draws_at(stage, seed):  # every generator of the stage (STYLE §6.5)
                block, code = gate(ctx, d)
                if block is None or code is not None:
                    continue
                k = B.binding_key(block, d.template, d.question)
                keyed.setdefault(k, B.KeyDraws(block, k)).draws.append(d)
    print(f"bind: {len(keyed)} keys from {len(ctx.stages())} stages in {time.time() - t0:.1f} s", file=sys.stderr)
    ex_by_key = collections.defaultdict(list)
    for ex in ctx.fam.exemplars:
        if ex.source != "sampler" or ex.tool not in ctx.lanes.get((ex.stage, ex.lane), {}):
            continue
        d = ctx.drawer.draw_lane(ex.stage, ex.lane, ex.seed)  # keyed (stage, lane, seed), never (stage, seed)
        if d is None:
            continue  # no generator draws the exemplar's lane at its seed; the admit exemplar report names it
        block = ctx.fam.blocks[(ex.stage, ex.lane)][ex.tool]
        ex_by_key[B.binding_key(block, d.template, d.question)].append(ex)
    counts = collections.Counter()
    with PyExecutor(args.workers, timeout=args.bind_timeout) as ex:
        for n_key, k in enumerate(sorted(keyed), 1):
            kd = keyed[k]
            stage = kd.lane.get("stage")
            if kd.lane.get("tool") == "python":
                t = drafting_typing(kd.lane)
                if t is None:
                    status, res = "unbound", "the lane block declares no `type:`"
                else:
                    status, res = B.infer_python_key(kd, {ln: t for ln in kd.lane.lanes}, ex, ex_by_key.get(k, []))
            else:
                status, res = B.infer_lean_key(kd, ex_by_key.get(k, []), lambda e, lane=kd.lane: drafting_holes(lane, e))
            meta = {"lane_digest": B.lane_digest(kd.lane), "generator_digest": gen_digest[stage], "draws": len(kd.draws)}
            lock.entries.pop(k, None)
            lock.unbound.pop(k, None)
            if status == "bound":
                lock.entries[k] = {**res, **meta}
            else:
                lock.unbound[k] = {"reason": res, **meta}
            counts[status] += 1
            print(f"bind [{n_key}/{len(keyed)}] {status} {k} ({len(kd.draws)} draws, {time.time() - t0:.0f} s)"
                  + ("" if status == "bound" else f": {res}"), file=sys.stderr, flush=True)
    Path(args.lock).parent.mkdir(parents=True, exist_ok=True)
    Path(args.lock).write_text(lock.to_json())
    print(f"bind: {dict(counts)} -> {args.lock} ({time.time() - t0:.1f} s)", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- admit

@dataclass
class Outcome:
    stage: str
    seed: int
    lane: str
    code: str | None = None  # None: admitted
    detail: str = ""
    row: dict = field(default_factory=dict)
    generator: str = ""  # the registered name of the generator that drew it (STYLE §6.5)
    tool: str = ""  # v2.4: the tool of the lane block the draw went to ("" when it has none)
    dual: bool = False  # v2.4: its lane has a Lean and a Python block (the draw key picked `tool`)


class PyCache:
    """Execution results keyed by (environment digest, body), in memory and,
    with a root, on disk. A timeout or a kill is stored like any other result:
    it is the program's behaviour, not an infrastructure failure (an executor
    failure raises instead)."""

    def __init__(self, root: Path | None, env_digest: str) -> None:
        self.root, self.env, self.mem = root, env_digest, {}
        if root:
            root.mkdir(parents=True, exist_ok=True)

    def _path(self, body: str) -> Path | None:
        if not self.root:
            return None
        return self.root / ("py-" + hashlib.sha256((self.env + "\0" + body).encode()).hexdigest() + ".json")

    def get(self, body: str):
        if body in self.mem:
            return self.mem[body]
        p = self._path(body)
        if p and p.exists():
            self.mem[body] = json.loads(p.read_text())
            return self.mem[body]
        return None

    def put(self, body: str, value: dict) -> dict:
        self.mem[body] = value
        p = self._path(body)
        if p:
            p.write_text(json.dumps(value))
        return value


def compiler_version(block, em: E.Emitted) -> str:
    """sha256 of what the body is a function of besides the question: the
    emitter, the lane block (templates, `bind:`, `proof:`, typing) and the
    selected bind line and surface; for an op lane (STYLE §8.5) also the op
    compiler, printer, transcriber and op modules (`OC.op_table_digest`), so
    an emitter change moves the field (Spec 03 S3-PL)."""
    f = em.filled
    parts = [E.EMITTER_VERSION, B.lane_digest(block), f.bind.text, f.bind_index, f.surface]
    if f.variant >= 0:  # v2.4: the program variant the draw key picked
        parts.append(f.alt)
    if block.is_op_lane:
        parts.append(OC.op_table_digest())
    blob = json.dumps(parts, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def base_row(ctx: Context, draw, block, em: E.Emitted, env_digest: str) -> dict:
    tool = em.tool
    # Spec 03 R-10: the bare question, no tool phrase; T-012 (STYLE §2.1): a dual lane's question ends with
    # its tool's identifier line, so one question has one tool token. The emitter read the bare question.
    question = tool_question(draw.question, tool, ctx.fam.is_dual(draw.stage, draw.lane))
    guess = E.guess_of(draw.answer)
    record = E.render_record(question, tool, em.body, guess)
    tokens = ctx.drawer.count(record)
    row = {
        "stage": draw.stage, "lane": draw.lane, "seed": draw.seed, "channel": "tool", "tool": tool,
        "kind": em.kind, "outcome": em.outcome, "type": em.typing[0], "read": em.typing[1],
        "question": question, "body": em.body, "guess": guess, "dsl_answer": draw.answer,
        "record": record, "tokens": tokens, "over_512": tokens > TOKEN_SOFT_CAP,
        "bind_line": em.filled.bind_index, "surface": em.filled.surface,
        "program_digest": hashlib.sha256(em.body.encode()).hexdigest()[:16],
        "compiler_version": compiler_version(block, em),
        "environment_digest": env_digest, "contract": ("STYLE §8.5 op lane" if block.is_op_lane else f"STYLE v{style_version()} lane block"),
        "instance": draw.instance,  # `instances.instance_key`: links the row's held-out group (`pool_rules.split_keys`)
    }
    if em.filled.holes:
        row["hole"] = " ; ".join(em.filled.holes)
    if em.filled.variant >= 0:  # v2.4 (K1): the 1-based program template the draw key picked from the variant list
        row["variant"] = em.filled.alt + 1
    if ctx.fam.is_dual(draw.stage, draw.lane):  # v2.4 (K2): the draw key picked this tool
        row["dual"] = True
    return row


def emit_or_reject(ctx: Context, draw) -> tuple:
    """Steps 2-6 for one draw: (Outcome, block, Emitted) or (Outcome with a
    reject code, None, None)."""
    out = Outcome(draw.stage, draw.seed, draw.lane, generator=getattr(draw, "generator", ""))
    block, code = gate(ctx, draw)
    out.tool = block.get("tool") if block is not None else ""
    out.dual = ctx.fam.is_dual(draw.stage, draw.lane)
    if code is not None:
        out.code = code
        return out, None, None
    amb = C.ambiguous_hyphens(draw.answer)
    if amb:
        out.code, out.detail = "ambiguous_hyphen", repr(amb)
        return out, None, None
    try:
        em = E.emit(block, draw.question, E.guess_of(draw.answer), draw_key(ctx, draw))
    except E.EmitError as exc:
        out.code, out.detail = exc.code, exc.detail
        return out, None, None
    return out, block, em


def judge_python(res: dict, draw, typing: tuple) -> tuple:
    """(code or None, detail) for one executed body (step 7)."""
    if res["rc"] == "timeout":
        return "exec_timeout", res["exc"]
    if res["rc"] != 0:
        return "exec_error", res["exc"] or f"exit {res['rc']}"
    if res["err"]:
        return "exec_error", f"stderr: {res['err'][:200]}"
    typ, read = typing
    try:
        printed = C.read_stdout(res["out"], typ)
    except C.ValueError_ as exc:
        return "output_unreadable", str(exc)
    try:
        guessed = C.read_guess(E.guess_of(draw.answer), typ, read)
    except C.ValueError_ as exc:
        return "guess_unreadable", str(exc)
    if not C.same(guessed, printed, typ):
        return "answer_mismatch", f"printed {res['out'].strip()!r}, guess {draw.answer!r}"
    if not C.same_form(guessed, printed, typ):
        return "answer_form_mismatch", f"printed {res['out'].strip()!r} is guess {draw.answer!r} in another form (L95)"
    return None, ""


# The training shape a response must render in (Spec 03 §3.1), with the default
# strings: admission refuses a response the SmolLM2 pool could not render.
RESPONSE_FORMAT = RecordFormatConfig(mode=MODE_THINK_BOXED).bind(F.EOS)


def judge_response(row: dict, res: dict) -> tuple:
    """(code or None, detail) for the row's `response` against its body's run
    (step 7b, after `judge_python` admitted the stdout).

    The response must be the stdout of `row["body"]` with its final newline
    removed, byte for byte (`response_mismatch`: a row whose response came from
    anywhere but this run). It is refused (`response_malformed`) when the
    stdout has no final newline (the print did not end the output), when it
    starts or ends with whitespace (the answer tokens of the rendered record
    would take in the framing newlines), or when it cannot render in the
    Spec 03 §3.1 shape (a reserved record string inside it).
    """
    out = res["out"]
    if not out.endswith("\n"):
        return "response_malformed", f"stdout {out[-40:]!r} does not end in a newline"
    want = response_of_stdout(out)
    got = row.get("response")
    if got != want:
        return "response_mismatch", f"row response {got!r} is not the body's stdout {want!r}"
    if want != want.strip():
        return "response_malformed", f"response {want[:60]!r} starts or ends with whitespace"
    try:
        RESPONSE_FORMAT.render_tool(row["question"], row["tool"], row["body"], want)
    except ValueError as exc:
        return "response_malformed", str(exc)
    return None, ""


def judge_lean_response(row: dict, verdict) -> tuple:
    """(code or None, detail) for an admitted Lean row's `response` (Spec 03
    R-1, step 7b for Lean): the kernel's output for the body checked as its own
    file (`lean_batch.lean_response` of the body's messages; empty when it
    prints none). Refused (`response_malformed`) when it would not render in
    the Spec 03 §3.1 shape with the row's answer spans. Admission writes the
    response from the verdict, so a `response_mismatch` here means the row
    carries a response this run did not print. A body the kernel accepts
    with a message (an unused-variable warning, the one warning a verdict
    lets through) is refused `lean_response_not_empty`: R-1's response is
    empty on success, and no record trains a kernel warning (maintainer
    2026-10-05). The fix is in the lane (DESIGN-GUIDE N-119)."""
    from olympiad_data.tool_records import lean_batch as LB

    want = LB.lean_response(verdict.messages)
    if row.get("response") != want:
        return "response_mismatch", f"row response {row.get('response')!r} is not the kernel output {want!r}"
    if want:
        return "lean_response_not_empty", f"the kernel printed {want[:300]!r}"
    try:
        RESPONSE_FORMAT.render_tool(row["question"], row["tool"], row["body"], want, answer_spans=row["answer_spans"])
    except ValueError as exc:
        return "response_malformed", str(exc)
    return None, ""


def add_lean_answer(rows: list) -> None:
    """Spec 03 R-1 / T-210 for admitted Lean rows: with the SmolLM2 run's
    tokenizer, count the §3.1 render (`trained_tokens`, `trained_over_512`)
    and check that the row's answer spans can be weighed: every span must be
    covered by tokens (`token_answer_mask_spans`; since S3-LQ a token that
    takes in a character outside a span is weighed with it, so a SmolLM2
    merge such as `)}` or ` ((` keeps its span). A span no token covers is a
    bug in span placement, not a property of the row: it raises."""
    if not rows:
        return
    from olympiad_data.core.record_format import token_answer_mask_spans
    from olympiad_data.tool_records import trained_form as TF

    tokenizer, fmt = TF.trained_tokenizer()
    if fmt != RESPONSE_FORMAT:
        raise RuntimeError(f"the trained record format {fmt} is not the one admission checks responses in "
                           f"({RESPONSE_FORMAT}): family.EOS and the tokenizer's EOS differ")
    rendered = [fmt.render_tool(r["question"], r["tool"], r["body"], r["response"], answer_spans=r["answer_spans"])
                for r in rows]
    enc = tokenizer([x.text for x in rendered], add_special_tokens=True, return_tensors=None, return_offsets_mapping=True)
    for row, rec, ids, offsets in zip(rows, rendered, enc["input_ids"], enc["offset_mapping"], strict=True):
        row["trained_tokens"] = len(ids)
        row["trained_over_512"] = len(ids) > TOKEN_SOFT_CAP
        token_answer_mask_spans(offsets, rec.answer_spans, rec.text)


def add_trained_tokens(rows: list) -> None:
    """Spec 03 T-210: set `trained_tokens` (the token count of the §3.1 render
    of question, tool, body and response, with the SmolLM2 run's tokenizer,
    `trained_form`) and `trained_over_512` on every admitted Python row.
    `tokens`/`over_512` stay the stored tag form's count until migration.
    Tool records are never rejected for length (C-12); this is a count."""
    if not rows:
        return
    from olympiad_data.tool_records import trained_form as TF

    tokenizer, fmt = TF.trained_tokenizer()
    if fmt != RESPONSE_FORMAT:
        raise RuntimeError(f"the trained record format {fmt} is not the one admission checks responses in "
                           f"({RESPONSE_FORMAT}): family.EOS and the tokenizer's EOS differ")
    counts = TF.trained_counts([(r["question"], r["tool"], r["body"], r["response"]) for r in rows], tokenizer, fmt)
    for row, n in zip(rows, counts, strict=True):
        row["trained_tokens"] = n
        row["trained_over_512"] = n > TOKEN_SOFT_CAP


def trained_tokenizer_name(outcomes: list) -> str | None:
    """The base tokenizer `trained_tokens` were counted with, or None when no
    admitted row has a trained count."""
    if not any(o.code is None and "trained_tokens" in o.row for o in outcomes):
        return None
    from olympiad_data.tool_records import trained_form as TF

    return TF.model_tokenizer_name()


def collision_target(row: dict) -> tuple:
    """What one question must agree on across its records: the answer target. A Python row's target is its
    `response` (the stdout, Spec 03 §3.1); its program may differ between draws, since the draw key picks the
    emitter variant per seed and the program may be non-unique (maintainer 2026-09-29; S3-DEC found 151 band 3-4
    draws of a repeated question rejected for a program variant alone). Any other row: its record bytes."""
    if row.get("tool") == "python" and "response" in row:
        return ("python", row["response"])
    return (row.get("tool"), row["record"])


def collision_gate(outcomes: list) -> int:
    """Step 9: one visible question, one answer target, across every stage of
    the run (REVIEW-2 M-12: 16.11 and 23.1 share 214 questions). Records of
    one question with the same target (`collision_target`) are fine; a
    different target rejects every side. Returns the number of rejected
    records."""
    by_q = collections.defaultdict(list)
    for o in outcomes:
        if o.code is None:
            by_q[o.row["question"]].append(o)
    n = 0
    for group in by_q.values():
        if len({collision_target(o.row) for o in group}) > 1:
            where = sorted({f"{o.stage}/{o.seed}" for o in group})
            for o in group:
                o.code, o.detail = "collision", f"{len(group)} records share this question with different answer targets: {where[:6]}"
                n += 1
    return n


def outcome_index(outcomes: list) -> dict:
    """{(stage, lane, seed): outcome} over the drawn outcomes and
    {("draw_error", stage, seed): outcome} for a generator that raised. A
    repeated (stage, lane, seed) raises DrawKeyCollision: one outcome would
    shadow the other, as the (stage, seed) index of the single-generator
    path would have shadowed a second generator's draw."""
    idx: dict = {}
    for o in outcomes:
        if o.code == "draw_error":
            idx.setdefault(("draw_error", o.stage, o.seed), o)
            continue
        key = (o.stage, o.lane, o.seed)
        if key in idx:
            raise DrawKeyCollision(f"two outcomes share the draw key {key}")
        idx[key] = o
    return idx


def exemplar_report(ctx: Context, outcomes: dict, seeds: tuple) -> dict:
    """Byte comparison of every sampler exemplar in the selection whose seed
    is in the run, with the match count per band. An exemplar whose draw a
    pool rule holds out (`POOL_RULE_CODES`: its stage is untrained, its lane
    is under the instance floor) is listed under `held`, not `rejected`: the
    lane block is not at fault, and its bytes are checked again when the rule
    lets the lane back in."""
    rep = {"match": 0, "mismatch": [], "rejected": [], "held": [], "out_of_range": 0,
           "match_by_band": collections.Counter()}
    for ex in ctx.fam.exemplars:
        if ex.source != "sampler" or ex.tool not in ctx.lanes.get((ex.stage, ex.lane), {}):
            continue
        if not seeds[0] <= ex.seed <= seeds[1]:
            rep["out_of_range"] += 1
            continue
        o = outcomes.get((ex.stage, ex.lane, ex.seed))  # (stage, lane, seed): two generators may share a seed
        if o is None:
            err = outcomes.get(("draw_error", ex.stage, ex.seed))
            code, detail = ("draw_error", err.detail) if err is not None else ("not_in_run", "")
            rep["rejected"].append({"stage": ex.stage, "seed": ex.seed, "lane": ex.lane, "code": code, "detail": detail})
        elif o.dual and o.tool != ex.tool:  # v2.4: a dual lane's draw key picked the other tool at this seed (L83 fails the record)
            rep["rejected"].append({"stage": ex.stage, "seed": ex.seed, "lane": ex.lane, "code": "tool_not_picked",
                                    "detail": f"the draw key picks {o.tool}; the exemplar is {ex.tool}"})
        elif o.code in POOL_RULE_CODES:
            rep["held"].append({"stage": ex.stage, "seed": ex.seed, "lane": ex.lane, "code": o.code})
        elif o.code is not None:
            rep["rejected"].append({"stage": ex.stage, "seed": ex.seed, "lane": ex.lane, "code": o.code, "detail": o.detail})
        elif o.row["record"] == ex.raw:
            rep["match"] += 1
            rep["match_by_band"][str(stage_band(ex.stage))] += 1
        else:
            rep["mismatch"].append({"stage": ex.stage, "seed": ex.seed, "lane": ex.lane, "exemplar": ex.raw, "emitted": o.row["record"]})
    rep["match_by_band"] = dict(sorted(rep["match_by_band"].items(), key=lambda kv: int(kv[0])))
    return rep


def run_lean(pending: list, lean_env: str, batch_size: int, jobs: int, cache_root: Path | None) -> dict:
    """Kernel-check every pending Lean item [(Outcome, draw, Item)]. Items
    are deduplicated by their text (`lean_batch.VerdictCache.key`) and
    batched within one band, so the slot time of a band is the Lean time of
    its own batches. With `cache_root`, verdicts are kept in
    `<cache_root>/lean` (`VerdictCache`): an item checked by an earlier run
    under the same runner and remote environment is not checked again.
    Returns {"verdicts": {index: Verdict}, "bands": {band: stats}, "unique": n}."""
    from olympiad_data.tool_records import lean_batch as LB

    cache = LB.VerdictCache(cache_root / "lean" if cache_root else None, lean_env)
    uniq: dict = {}
    band_of: dict = {}
    for i, (o, _, item) in enumerate(pending):
        k = cache.key(item)
        uniq.setdefault(k, []).append(i)
        band_of.setdefault(k, stage_band(o.stage))

    stats = collections.defaultdict(lambda: {"batches": 0, "checked": 0, "failed": 0, "lean_ms": 0, "wall_ms": 0,
                                             "reruns": 0, "cached": 0})
    results, todo = {}, collections.defaultdict(list)
    for k, idxs in uniq.items():
        v = cache.get(pending[idxs[0]][2])
        if v is not None:
            results[k] = v
            stats[band_of[k]]["cached"] += 1
        else:
            todo[band_of[k]].append(k)
    batches = [(band, keys[i:i + batch_size]) for band, keys in sorted(todo.items()) for i in range(0, len(keys), batch_size)]

    def one(job):
        band, keys = job
        items = [pending[uniq[k][0]][2] for k in keys]
        return band, keys, LB.run_batch(items)

    done = 0
    with ThreadPoolExecutor(max(1, jobs)) as pool:
        for band, keys, br in pool.map(one, batches):
            s = stats[band]
            s["batches"] += 1
            s["checked"] += br.n
            s["failed"] += sum(not v.ok for v in br.verdicts)
            s["lean_ms"] += br.lean_ms
            s["wall_ms"] += br.wall_ms
            s["reruns"] += br.reruns
            for k, v in zip(keys, br.verdicts, strict=True):
                results[k] = v
                cache.put(pending[uniq[k][0]][2], v)
            done += 1
            print(f"lean: batch {done}/{len(batches)} band {band}: {br.n} bodies, {sum(not v.ok for v in br.verdicts)} failed, "
                  f"{br.lean_ms / 1000:.1f} s slot", file=sys.stderr, flush=True)
    verdicts = {}
    for k, idxs in uniq.items():
        for i in idxs:
            verdicts[i] = results[k]
    return {"verdicts": verdicts, "bands": {b: dict(s) for b, s in sorted(stats.items())}, "unique": len(uniq)}


# `ht…` fails when a hole cannot take its declared `hole-type:` (REVIEW-2 B-2): a lane defect, not an instance one.
LEAN_THEOREM_CODE = {"t": "lean_rejected", "u": "uniqueness_failed", "w": "witness_failed"}


def lean_theorem_code(name: str) -> str:
    """The reject code of a failed side theorem."""
    if name.startswith("ht"):
        return "hole_type_failed"
    return LEAN_THEOREM_CODE.get(name, "exclusivity_failed")


def band_summary(outcomes: list, lean_bands: dict, exemplars: dict) -> dict:
    """Per band: draws, admitted, reject codes, answer_mismatch, records over
    512 tokens (stored form, and trained form over the rows that have one,
    T-210), exemplar byte matches, and the Lean slot time."""
    per = collections.defaultdict(lambda: {"draws": 0, "admitted": 0, "by_code": collections.Counter(),
                                           "over_512": 0, "trained_counted": 0, "trained_over_512": 0,
                                           "tools": collections.Counter()})
    for o in outcomes:
        b = per[stage_band(o.stage)]
        b["draws"] += 1
        b["by_code"][o.code or "admitted"] += 1
        if o.code is None:
            b["admitted"] += 1
            b["over_512"] += int(o.row["over_512"])
            if "trained_tokens" in o.row:
                b["trained_counted"] += 1
                b["trained_over_512"] += int(o.row["trained_over_512"])
            b["tools"][o.row["tool"]] += 1
    ex_by_band = collections.defaultdict(lambda: {"match": 0, "mismatch": 0, "rejected": 0})
    for key in ("mismatch", "rejected"):
        for r in exemplars[key]:
            ex_by_band[stage_band(r["stage"])][key] += 1
    for band, n in exemplars["match_by_band"].items():
        ex_by_band[int(band)]["match"] = n
    out = {}
    for band in sorted(per):
        b = per[band]
        ls = lean_bands.get(band, {})
        out[str(band)] = {
            "draws": b["draws"], "admitted": b["admitted"], "by_code": dict(sorted(b["by_code"].items())),
            "answer_mismatch": b["by_code"].get("answer_mismatch", 0), "over_512": b["over_512"],
            "trained_counted": b["trained_counted"], "trained_over_512": b["trained_over_512"],
            "tools": dict(b["tools"]), "exemplars": ex_by_band[band],
            "lean_slot_s": round(ls.get("lean_ms", 0) / 1000, 1), "lean": ls,
        }
    return out


def trained_context_limit() -> int:
    """The model context of the SmolLM2 run (`trained_form.model_context_limit`)."""
    from olympiad_data.tool_records import trained_form as TF

    return TF.model_context_limit()


def apply_pool_rules(outcomes: list, marks_inputs: dict, cfg: PR.PoolRuleConfig) -> dict:
    """The W-ADM pool rules over the admitted outcomes (`pool_rules`), after the collision gate: the removal rules
    give a removed outcome its one reject code; the weight rules write `weight_spans`/`weight_rule` on the Lean rows
    they change (`answer_spans` stay: the RL reader and the tool scorer read them); every kept row gets its
    `split_key`. `marks_inputs` maps id(outcome) of a Lean row to (block, Emitted, question), the inputs of
    `ops.lean.answer_marks`. Returns the manifest's report."""
    live = [o for o in outcomes if o.code is None]
    removed = PR.apply_removals([o.row for o in live], cfg)
    for i, (code, detail) in removed.items():
        live[i].code, live[i].detail = code, detail
    kept = [o for i, o in enumerate(live) if i not in removed]
    rows = [o.row for o in kept]

    def unpaired(i: int):
        block, em, question = marks_inputs[id(kept[i])]
        return LL.answer_marks(block, em, question, paired=False).spans

    reweighed = PR.reweigh(rows, unpaired)
    for i, rw in reweighed.items():
        rows[i]["weight_spans"], rows[i]["weight_rule"] = [list(s) for s in rw.spans], rw.rule
    keys = PR.split_keys(rows)
    for row, key in zip(rows, keys, strict=True):
        row["split_key"] = key
    by_band = collections.defaultdict(collections.Counter)
    for i, (code, _) in removed.items():
        by_band[str(stage_band(live[i].stage))][code] += 1
    for i, rw in reweighed.items():
        by_band[str(stage_band(kept[i].stage))]["weight:" + rw.rule] += 1
    groups = collections.Counter(keys)
    return {
        "config": cfg.as_dict(),
        "removed": dict(collections.Counter(code for code, _ in removed.values())),
        "reweighed": dict(collections.Counter(rw.rule for rw in reweighed.values())),
        "one_outcome_stages": sorted(PR.one_outcome_stages(rows), key=stage_sort_key),
        "by_band": {b: dict(c) for b, c in sorted(by_band.items(), key=lambda kv: int(kv[0]))},
        "split": {"rows": len(rows), "groups": len(groups), "largest_group": max(groups.values(), default=0),
                  "heldout_rows_at_modulus_10": sum(PR.heldout_key(k, 10) for k in keys)},
    }


def cmd_admit(args) -> int:
    from olympiad_data.tool_records import lean_batch as LB
    from olympiad_data.tool_records.pyexec import PyExecutor

    bands, seeds = parse_range(args.bands), parse_range(args.seeds)
    tools = set(args.tools.split(","))
    files = [Path(f) for f in args.family.split(",")] if args.family else None
    ctx = build_context(bands, tools, args.difficulty, files)
    if args.lanes:
        wanted = {tuple(x.split("/", 1)) for x in args.lanes.split(",")}
        ctx.lanes = {k: v for k, v in ctx.lanes.items() if k in wanted}
    stages = ctx.stages()
    if args.stages:
        wanted_st = set(args.stages.split(","))
        ctx.lanes = {k: v for k, v in ctx.lanes.items() if k[0] in wanted_st}
        stages = sorted({s for s in wanted_st if bands[0] <= stage_band(s) <= bands[1]}, key=stage_sort_key)
    # `--lanes` keeps only the named lanes' draws. `--stages` selects stages and keeps EVERY draw of them: a draw
    # whose lane has no lane block rejects `no_lane_block` or `status_none` (gate) instead of vanishing, so a lane
    # no family file covers (a second generator's, STYLE §6.5) shows in the run that selected its stage. A selected
    # stage with no lane block at all (every lane `none`, 74.5) is drawn too (H4, 2026-09-29: it was dropped, since
    # the stage list came from the blocks only, and its 400 draws vanished from the run's counts).
    restricted = bool(args.lanes)
    # The pool rules (maintainer 2026-11-06): ruling 5 holds out the selected stages no production schedule trains,
    # ruling 1 the lanes under the instance floor (counted per stage below, before its draws are gated).
    trained = trained_stages()
    ctx.untrained = frozenset(st for st in stages if st not in trained)
    if args.instance_floor < 0:
        raise SystemExit(f"--instance-floor must be >= 0, got {args.instance_floor}")
    ctx.floor = args.instance_floor
    out_dir = Path(args.out)
    (out_dir / "admitted").mkdir(parents=True, exist_ok=True)
    cache_root = Path(args.cache) if args.cache else None
    lean_env = LB.remote_environment() if "lean" in tools else ""
    t0 = time.time()
    outcomes, py_pending, lean_pending = [], [], []
    marks_inputs: dict = {}  # id(outcome) -> (block, Emitted, question) of a Lean row, for `pool_rules.reweigh`
    with PyExecutor(args.workers) as ex:
        if ex.mode != "bwrap" and not args.allow_partial_sandbox:
            raise SystemExit(f"admission needs the bwrap sandbox; this host gives {ex.isolation!r} "
                             f"({ex.fallback_reason}). Pass --allow-partial-sandbox to admit under it anyway; "
                             "the environment digest of every row then names the missing isolation.")
        py_env = ex.environment_digest
        py_digest_fields = ex.digest_fields
        lean_digest = LB.environment_digest(lean_env) if lean_env else ""
        cache = PyCache(cache_root / "py" if cache_root else None, py_env)
        gen_digests, stage_generators = {}, {}
        for stage in stages:
            try:
                gen_digests[stage] = ctx.drawer.generator_digest(stage)
            except Exception as exc:  # recorded per stage; the draws below reject with the same error
                gen_digests[stage] = f"draw_error: {exc!r}"[:200]
            try:
                gen_names = ctx.drawer.generator_names(stage)
            except KeyError as exc:  # a lane block for a stage no generator registers: every seed is a draw_error
                outcomes += [Outcome(stage, seed, "?", "draw_error", repr(exc)[:300]) for seed in range(seeds[0], seeds[1] + 1)]
                continue
            stage_generators[stage] = list(gen_names)
            cached: dict = {}  # (seed, generator index) -> Draw, or the exception the generator raised

            def draw_at(seed: int, j: int, stage=stage, cached=cached):
                if (seed, j) not in cached:
                    try:
                        cached[(seed, j)] = ctx.drawer.draw(stage, seed, j)
                    except Exception as exc:  # noqa: BLE001  kept: the run loop rejects it as `draw_error`
                        cached[(seed, j)] = exc
                return cached[(seed, j)]

            if stage not in ctx.untrained:  # ruling 1: counted over seeds 1-400 whatever the run's seeds (and the manifest
                # reports every lane's count even when `--instance-floor 0` turns the rule off)
                floor_draws = []
                for seed in range(I.FLOOR_SEEDS[0], I.FLOOR_SEEDS[1] + 1):
                    ok = [d for d in (draw_at(seed, j) for j in range(len(gen_names))) if not isinstance(d, Exception)]
                    check_draw_keys(stage, seed, [d.lane for d in ok])
                    floor_draws += ok
                count_instances(ctx, floor_draws)
            for seed in range(seeds[0], seeds[1] + 1):
                drawn = []
                for j, gen_name in enumerate(gen_names):  # every generator the stage trains on (STYLE §6.5)
                    d = draw_at(seed, j)
                    if isinstance(d, Exception):  # a generator that raises is a reject with its message, never skipped
                        outcomes.append(Outcome(stage, seed, "?", "draw_error", repr(d)[:300], generator=gen_name))
                    else:
                        drawn.append(d)
                # every outcome is keyed (stage, lane, seed); two generators that draw one lane at one seed break
                # the key, so the job stops (DrawKeyCollision) instead of letting one draw shadow the other
                check_draw_keys(stage, seed, [d.lane for d in drawn])
                for d in drawn:
                    if restricted and (stage, d.lane) not in ctx.lanes:  # `--lanes` names (stage, lane), every tool
                        continue
                    o, block, em = emit_or_reject(ctx, d)
                    outcomes.append(o)
                    if em is None:
                        continue
                    if em.tool == "python":
                        o.row = base_row(ctx, d, block, em, py_env)
                        py_pending.append((o, d, em.typing))
                        continue
                    try:
                        extra, names = E.check_theorems(block, em)
                    except E.EmitError as exc:
                        o.code, o.detail = exc.code, exc.detail
                        continue
                    o.row = base_row(ctx, d, block, em, lean_digest)
                    o.row["checks"] = list(names)
                    marks = LL.answer_marks(block, em, d.question)  # Spec 03 R-1: the value in the statement
                    o.row["answer_spans"], o.row["answer_rule"] = [list(s) for s in marks.spans], marks.rule
                    marks_inputs[id(o)] = (block, em, d.question)
                    lean_pending.append((o, d, LB.Item(em.body, extra, names)))
        t_emit = time.time() - t0
        bodies = [o.row["body"] for o, _, _ in py_pending]
        todo = sorted({b for b in bodies if cache.get(b) is None})
        for b, r in zip(todo, ex.run_many(todo)):
            cache.put(b, {"rc": r.rc, "out": r.out, "err": r.err, "exc": r.exc})
        t_py = time.time() - t0 - t_emit
        for o, d, typing in py_pending:
            res = cache.get(o.row["body"])
            o.code, o.detail = judge_python(res, d, typing)
            if o.code is None:  # Spec 03 §3.1: the row carries the stdout it will be trained to predict
                o.row["response"] = response_of_stdout(res["out"])
                o.code, o.detail = judge_response(o.row, res)
        add_trained_tokens([o.row for o, _, _ in py_pending if o.code is None])
    lean_stats = {"bands": {}, "unique": 0}
    if lean_pending:
        lean_stats = run_lean(lean_pending, lean_env, args.lean_batch, args.lean_jobs, cache_root)
        for i, (o, _, _) in enumerate(lean_pending):
            v = lean_stats["verdicts"][i]
            if not v.ok:
                o.code = lean_theorem_code(v.theorem)
                o.detail = f"{v.theorem}: {v.reason}"
                continue
            o.row["response"] = LB.lean_response(v.messages)  # Spec 03 R-1: what the kernel printed for the body
            o.code, o.detail = judge_lean_response(o.row, v)
        add_lean_answer([o.row for o, _, _ in lean_pending if o.code is None])
    t_lean = time.time() - t0 - t_emit - t_py
    n_coll = collision_gate(outcomes)
    pool_cfg = PR.PoolRuleConfig(context_limit=args.context_limit if args.context_limit >= 0 else trained_context_limit(),
                                 one_step_digits=args.one_step_digits, body_cap=args.body_cap,
                                 distinct_share=args.distinct_share)
    pool_report = apply_pool_rules(outcomes, marks_inputs, pool_cfg)
    wall = time.time() - t0
    by_stage = collections.defaultdict(list)
    for o in outcomes:
        if o.code is None:
            by_stage[o.stage].append(o.row)
    for stage, rows in by_stage.items():
        with open(out_dir / "admitted" / f"{stage}.jsonl", "w") as f:
            for r in sorted(rows, key=lambda r: (r["seed"], r["lane"])):
                f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    with open(out_dir / "rejects.jsonl", "w") as f:
        for o in outcomes:
            if o.code is not None:
                f.write(json.dumps({"stage": o.stage, "seed": o.seed, "lane": o.lane, "generator": o.generator,
                                    "tool": o.tool, "code": o.code, "detail": o.detail},
                                   ensure_ascii=False, sort_keys=True) + "\n")
    per_lane = collections.defaultdict(collections.Counter)
    for o in outcomes:  # v2.4: a dual lane counts per tool, `stage/lane/tool`
        per_lane[f"{o.stage}/{o.lane}" + (f"/{o.tool}" if o.dual else "")][o.code or "admitted"] += 1
    by_code = collections.Counter(o.code or "admitted" for o in outcomes)
    held = {f"{o.stage}/{o.lane}" for o in outcomes if o.code == "instance_floor"}
    pool_rules = {
        "instance_floor": ctx.floor, "floor_seeds": "-".join(map(str, I.FLOOR_SEEDS)),
        "held_lanes": {k: ctx.instances[tuple(k.split("/", 1))] for k in sorted(held, key=lambda k: (stage_sort_key(k.split("/", 1)[0]), k))},
        "untrained_stages": sorted(ctx.untrained, key=stage_sort_key),
        "instances_per_lane": {f"{st}/{ln}": n for (st, ln), n in sorted(ctx.instances.items(), key=lambda kv: (stage_sort_key(kv[0][0]), kv[0][1]))},
        "admitted_pool": pool_report,  # W-ADM: the rules over the admitted rows (`apply_pool_rules`)
    }
    exemplars = exemplar_report(ctx, outcome_index(outcomes), seeds)
    manifest = {
        "bands": args.bands, "seeds": args.seeds, "tools": sorted(tools), "difficulty": args.difficulty,
        "style_version": style_version(), "emitter_version": E.EMITTER_VERSION,
        "family_sha256": hashlib.sha256("".join(p.read_text() for p in ctx.fam.files).encode()).hexdigest()[:16],
        "generator_draw_digests": gen_digests,
        "stage_generators": {st: names for st, names in stage_generators.items() if len(names) > 1},
        "python_environment": py_digest_fields, "python_environment_digest": py_env,
        "lean_environment": lean_env, "lean": {"unique_bodies": lean_stats["unique"], "bands": lean_stats["bands"]},
        "draws": len(outcomes), "admitted": by_code.get("admitted", 0), "by_code": dict(sorted(by_code.items())),
        "collisions": n_coll, "over_512": sum(1 for o in outcomes if o.code is None and o.row["over_512"]),
        # T-210: the trained form (§3.1 render, SmolLM2 run tokenizer) of the admitted rows that have one (Python)
        "trained_counted": sum(1 for o in outcomes if o.code is None and "trained_tokens" in o.row),
        "trained_over_512": sum(1 for o in outcomes if o.code is None and o.row.get("trained_over_512")),
        "trained_tokenizer": trained_tokenizer_name(outcomes),
        "per_band": band_summary(outcomes, lean_stats["bands"], exemplars),
        "per_lane": {k: dict(v) for k, v in sorted(per_lane.items())},
        "pool_rules": pool_rules,
        "exemplars": {"match": exemplars["match"], "mismatch": len(exemplars["mismatch"]),
                      "rejected": len(exemplars["rejected"]), "held": len(exemplars["held"]),
                      "out_of_range": exemplars["out_of_range"]},
        "timing_s": {"emit": round(t_emit, 2), "python_exec": round(t_py, 2), "lean": round(t_lean, 2),
                     "wall": round(wall, 2), "python_bodies_run": len(todo)},
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    (out_dir / "exemplars.json").write_text(json.dumps(exemplars, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: manifest[k] for k in ("draws", "admitted", "by_code", "collisions", "exemplars", "timing_s")},
                     ensure_ascii=False), file=sys.stderr)
    return 0


def cmd_proofs(args) -> int:
    """DRAFTING TOOL: print `proof:` lines derived from the exemplars of every
    Lean lane block that has none (`lean_proofs`). A family file that does
    not parse is reported and fails the command."""
    from olympiad_data.tool_records import lean_proofs as P

    out, bad = [], 0
    for path in F.family_files():
        try:
            fam = F.load_family([path])
        except F.FamilyError as exc:
            out.append(f"## {path.relative_to(F.REPO)}: DOES NOT PARSE: {exc}")
            bad += 1
            continue
        seen = set()
        blocks = [((st, ln), b) for (st, ln), by_tool in fam.blocks.items() for b in by_tool.values()]
        for (stage, _), block in sorted(blocks, key=lambda kv: kv[1].line):
            if block.get("tool") != "lean" or id(block) in seen or (block.list("proof") and not args.all):
                continue
            seen.add(id(block))
            exs = [e for e in fam.exemplars if e.tool == "lean" and e.stage == stage and e.lane in block.lanes]
            ps = P.derive(block, exs)
            out.append(f"## {path.relative_to(F.REPO)}:{block.line} {B.block_id(block)} ({len(exs)} exemplars)")
            out += P.proof_key_lines(ps, block)
    Path(args.out).write_text("\n".join(out) + "\n")
    print(f"proofs: {len(out)} lines -> {args.out}; {bad} file(s) did not parse", file=sys.stderr)
    return 1 if bad else 0


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("bind", "admit"):
        p = sub.add_parser(name)
        p.add_argument("--bands", default="2-8")
        p.add_argument("--seeds", default="1-400")
        p.add_argument("--difficulty", type=float, default=1.0)
        p.add_argument("--workers", type=int, default=2, help="Python zygotes (2: the workstation's UPS budget)")
    b = sub.choices["bind"]
    b.add_argument("--lock", required=True, help="the drafting output (never read by admission)")
    b.add_argument("--fresh", action="store_true", help="ignore an existing file at --lock")
    b.add_argument("--bind-timeout", type=float, default=0.5,
                   help="seconds per candidate program; a right binding of bands 2-8 runs in milliseconds")
    a = sub.choices["admit"]
    a.add_argument("--out", required=True)
    a.add_argument("--tools", default="python")
    a.add_argument("--lanes", default="", help="comma list of stage/lane to restrict to")
    a.add_argument("--stages", default="", help="comma list of stages to restrict to; every draw of every generator "
                   "of a selected stage gets an outcome (a lane with no block: `no_lane_block` or `status_none`)")
    a.add_argument("--family", default="", help="comma list of family files to read (default: every band-*/*.md)")
    a.add_argument("--cache", default="", help="execution cache directory (none by default)")
    a.add_argument("--lean-batch", type=int, default=40)
    a.add_argument("--allow-partial-sandbox", action="store_true", help="run Python under `unshare -rn` when bwrap cannot start (REVIEW-2 M-6)")
    a.add_argument("--lean-jobs", type=int, default=2, help="concurrent Lean batches (the 3070 serves 4 slots to every agent)")
    a.add_argument("--instance-floor", type=int, default=I.INSTANCE_FLOOR,
                   help=f"hold out a lane with fewer distinct instances over seeds {I.FLOOR_SEEDS[0]}-{I.FLOOR_SEEDS[1]} "
                   "(maintainer ruling 1, 2026-11-06; `instances.INSTANCE_FLOOR`); 0 turns the rule off")
    a.add_argument("--context-limit", type=int, default=-1,
                   help="refuse a row whose trained form is longer (`over_model_context`); -1 (default) reads the "
                   "model config (`trained_form.model_context_limit`), 0 turns the rule off")
    a.add_argument("--one-step-digits", type=int, default=0,
                   help="refuse a row whose weighted answer holds a numeral over N digits (`one_step_response`, "
                   "W1/W2 made pool-wide); 0 (default) is off: measured, not ruled")
    a.add_argument("--body-cap", type=int, default=0,
                   help="keep at most k rows per program per lane and tool (`body_cap`, decision D5); 0 (default) is off")
    a.add_argument("--distinct-share", type=float, default=0.0,
                   help="refuse a lane and tool whose distinct programs are fewer than s of its rows "
                   "(`distinct_share_floor`, decision D5); 0 (default) is off")
    pr = sub.add_parser("proofs", help="DRAFTING TOOL: derive `proof:` lines from exemplars")
    pr.add_argument("--out", required=True)
    pr.add_argument("--all", action="store_true", help="also blocks that already carry `proof:` lines")
    args = ap.parse_args(argv)
    return {"bind": cmd_bind, "admit": cmd_admit, "proofs": cmd_proofs}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
