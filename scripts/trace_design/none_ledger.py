"""The none ledger: every `none` coverage row with a checked defect class, the cross-stage duplicate and conflict
measures, and the DSL holdout.

Maintainer ruling 2026-11-06 (repair-queue note `.agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md`,
"Rulings 2026-11-06", the none plan): a `none` coverage row adds no tool row, but the defect behind it is in the old
DSL corpus. So (a) one ledger of every none row with a checked defect class, (b) a stage whose none reason breaks the
pretraining contract is held out of every phase that trains its DSL rows until its generator is fixed (the
curriculum's `dsl_holdout:`, read by `curriculum/phase_compose.py`), (c) the generator fixes follow (other work).
Duplicate stages and stages that draw another stage's question with another target (`CONFLICT_READINGS`) are held
the same way.

BEFORE A WAVE LANDS (run from the repository root, CPU only; every later worker follows this):

1. A census input moved: any file under `src/olympiad_data/generators/`, `language/`, `core/`, `vocab/`,
   `certification/` or `traces/`, `datasets/sample_draw.py`, `curriculum/stages.py`, or any other source file the
   census imported (`input_files` of the census JSON: the executed import closure). A generator or renderer fix, a
   new stage, a spinner bank, a certifier key. `check` says so. Rerun the census (about 5 min on 2 workers, under
   a CPU lock; it redraws every stage), then the ledger:

       flock /tmp/olympiad-phaseB-local-3.lock env OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= \
           ./.venv/bin/python scripts/trace_design/none_ledger.py census --workers 2
       ./.venv/bin/python scripts/trace_design/none_ledger.py ledger

2. Only a family file (a coverage row), a repair-queue note or a schedule fragment moved: the ledger only (no
   draw, under 2 s):

       ./.venv/bin/python scripts/trace_design/none_ledger.py ledger

3. `ledger` refuses when a none row matches no rule, a flag has no hand check, a conflict part has no reading, or
   a measured DSL trigger fires on a trained stage with no reading. Read the draws (`spotcheck --stage-re '<the
   wave's stages>'` on seeds 401-800, or the census), then add a `RULES`, `ACCEPTED`, `CONFLICT_READINGS` or
   `TRIGGER_READINGS` entry here, and rerun `ledger`. Never guess a class. When a fix makes a trigger stop firing,
   the stage is released and the test names the reading to delete.

4. `./.venv/bin/python scripts/trace_design/none_ledger.py check` must print "census, ledger, tsv and holdout are
   current". Land the four generated files with the wave: `none-ledger.tsv`, `none-ledger.md`,
   `none-ledger.census.json` (when step 1 ran) and `configs/runs/smollm2_dsl_holdout.yaml`.

The staleness test (`tests/curriculum/test_none_ledger.py`) fails until this is done and names the command.

Other subcommands: `measure` (re-measure existing census draws), `spotcheck --n 30 --seed 20261106`.

`census` draws seeds 1-400 of every stage of bands 2-84 (the runtime stage ids and the deprecated parents) at
difficulty 1.0 on the training path (`datasets.sample_draw.draw_sample`: every registered generator, the
deterministic spin, `ProblemFormatter.format`) into `ignored/none-ledger/census/<stage>.jsonl` (one line per draw:
generator, lane, question, answer, unspun template, sha1 of the trace body), then measures it into the committed
`none-ledger.census.json` (per-lane counts, the stage-pair overlaps, the conflicts, and the digest of the census
inputs). `ledger` and `check` read only that file and the family files, so they are cheap; the staleness test
(`tests/curriculum/test_none_ledger.py`) recomputes the digest and fails when the census inputs moved.

The classification rules, the closed class set and the contract-break rule are documented in
`docs/specs/03-tool-program-compiler/none-ledger.md` §1 and live in `CLASSES`, `RULES`, `ACCEPTED` and
`CONFLICT_READINGS` below.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

CENSUS = ROOT / "ignored/none-ledger/census"
CENSUS_JSON = ROOT / "docs/specs/03-tool-program-compiler/none-ledger.census.json"
SEEDS = range(1, 401)
DIFFICULTY = 1.0
BANDS = range(2, 85)
# Bump when the census record or the measurement code changes: it is part of the inputs digest.
CENSUS_VERSION = 3
# The files a census draw depends on, in two parts. (1) Fixed trees, data files included (banks, fixtures): the
# generators, the spinner and its banks, the formatter, the sampler, the stage registry, the certifier. (2) Every
# Python source file the census workers had loaded when they finished (`sys.modules`, recorded in the census JSON
# as `input_files`): the import closure as executed, so a helper a generator imports from elsewhere counts too. A
# change to any of them makes the committed census stale (`census_inputs_digest`). The schedule composers are not
# inputs unless a generator imports them: which stages train is read at ledger time.
CENSUS_INPUTS = (
    "src/olympiad_data/generators",
    "src/olympiad_data/language",
    "src/olympiad_data/core",
    "src/olympiad_data/vocab",
    "src/olympiad_data/certification",
    "src/olympiad_data/traces",
    "src/olympiad_data/datasets/sample_draw.py",
    "src/olympiad_data/curriculum/stages.py",
)
# Certification is slow (z3, recompute oracles), so the census certifies the first CERT_SEEDS seeds of every
# generator of every stage, not all 400. A shard sample fails after 3 failed attempts and stops the run, so a stage
# whose every certification attempt fails cannot train (Q-DSL W2: 26.2, 26.3).
CERT_SEEDS = range(1, 41)


def stage_key(stage: str) -> tuple:
    return tuple(int(p) for p in str(stage).split("."))


# ---------------------------------------------------------------------------
# Census: the training-path draws
# ---------------------------------------------------------------------------

def census_stages() -> list[str]:
    """Every stage the census draws: the runtime stage ids of bands 2-84 (old stages and registered siblings) and
    the deprecated parents of those bands that still have a generator (a deprecated parent keeps coverage rows).
    Read from the registry, never from the family files, so a new none row never changes the census."""
    from olympiad_data.curriculum.stages import _get_deprecated_stages
    from olympiad_data.datasets.sample_draw import stage_generator_names
    from olympiad_data.vocab.runtime_resolver import enumerate_runtime_stage_ids

    stages = {str(s) for s in enumerate_runtime_stage_ids(list(BANDS)) if "." in str(s)}
    for parent in _get_deprecated_stages():
        if int(parent.split(".")[0]) not in BANDS:
            continue
        try:
            stage_generator_names(parent)
        except KeyError:  # a parent id with no generator of its own (2.30, 3.15)
            continue
        stages.add(parent)
    return sorted(stages, key=stage_key)


def census_input_paths(loaded: list[str] | None = None) -> list[Path]:
    """The files the census depends on: every file under CENSUS_INPUTS, plus `loaded` (repository paths of the
    Python files the census workers had imported; `input_files` of the committed census)."""
    files = set()
    for rel in CENSUS_INPUTS:
        path = ROOT / rel
        files |= {path} if path.is_file() else {f for f in path.rglob("*") if f.is_file() and "__pycache__" not in
                                                f.parts and f.suffix != ".pyc"}
    files |= {ROOT / rel for rel in (loaded or [])}
    return sorted(files)


def census_inputs_digest(loaded: list[str] | None = None) -> str:
    """sha256 over CENSUS_VERSION, the seeds, the difficulty and every census input file (path and bytes, sorted; a
    file that no longer exists hashes as missing). Cheap: it reads source files, it draws nothing. `loaded`: the
    census's recorded `input_files` (default: read from the committed census JSON when it exists)."""
    if loaded is None and CENSUS_JSON.exists():
        loaded = json.loads(CENSUS_JSON.read_text()).get("input_files") or []
    h = hashlib.sha256(f"v{CENSUS_VERSION};seeds={SEEDS.start}-{SEEDS.stop - 1};d={DIFFICULTY};"
                       f"cert={CERT_SEEDS.start}-{CERT_SEEDS.stop - 1}".encode())
    for f in census_input_paths(loaded):
        h.update(str(f.relative_to(ROOT)).encode() + b"\0" + (f.read_bytes() if f.exists() else b"<missing>") + b"\0")
    return h.hexdigest()


def loaded_source_files() -> list[str]:
    """Repository paths of the Python source files this process has imported from `src/` (the executed import
    closure of the census)."""
    src = ROOT / "src"
    out = set()
    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if not path:
            continue
        p = Path(path).resolve()
        if p.suffix == ".py" and src in p.parents:
            out.add(str(p.relative_to(ROOT)))
    return sorted(out)


def body_digest(text: str) -> str:
    """sha1 of the trace body: the formatted text between the question and the answer block."""
    body = text.split("\n<|S|>", 1)[1].rsplit("<|A|>", 1)[0] if "\n<|S|>" in text else ""
    return hashlib.sha1(body.encode()).hexdigest()[:16]


def draw_stage(stage: str, spinner, formatter) -> list[dict]:
    """Seeds 1-400 of every generator of `stage`, as a training shard draws them. A generator error is a row
    with `error` (data, never hidden)."""
    from olympiad_data.datasets.sample_draw import draw_sample, stage_generator_names
    from olympiad_data.generators.registry import GeneratorRegistry

    out = []
    names = stage_generator_names(stage)
    for gi, name in enumerate(names):
        generator = GeneratorRegistry.get(name)
        for seed in SEEDS:
            try:
                problem, spun = draw_sample(generator, spinner, stage=stage, difficulty=DIFFICULTY, sample_seed=seed)
                text = formatter.format(spun).text
            except Exception as exc:  # noqa: BLE001  a generation failure is data
                out.append({"seed": seed, "gi": gi, "gen": name, "error": f"{type(exc).__name__}: {exc}"[:300]})
                continue
            row = {
                "seed": seed,
                "gi": gi,
                "gen": name,
                "lane": problem.problem_type,
                "q": text.split("\n<|S|>", 1)[0],
                "a": text.rsplit("<|A|>", 1)[1].split("<|/A|>", 1)[0].strip("\n"),
                "t": getattr(problem, "question_template", "") or "",
                "b": body_digest(text),
                "s": [str(getattr(step, "content", step)) for step in (getattr(problem, "steps", None) or [])],
            }
            if seed in CERT_SEEDS:
                row["cert"] = certification_outcome(problem)
            out.append(row)
    return out


def certification_outcome(problem) -> str:
    """"ok", or the certification error (type and message), for one drawn problem: the call a training shard makes
    before it trains a sample (`shard_manager._certify_problem_for_training`, policy `olympiad_certified`)."""
    from olympiad_data.datasets.shard_manager import _certify_problem_for_training

    try:
        _certify_problem_for_training(problem, required_level=None, policy="olympiad_certified")
    except Exception as exc:  # noqa: BLE001  a certification failure is the datum
        return f"{type(exc).__name__}: {exc}"[:240]
    return "ok"


def _census_worker(args: tuple) -> tuple:
    index, workers, stages, out_dir = args
    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.language import create_spinner
    from olympiad_data.vocab import build_augmented_tokenizer

    spinner = create_spinner(seed=0)  # the deterministic spin reads only the banks
    _tok, formatter = build_augmented_tokenizer(tokenizer_name="HuggingFaceTB/SmolLM2-135M", verbose=False)
    done = 0
    for stage in stages[index::workers]:
        path = Path(out_dir) / f"{stage}.jsonl"
        if path.exists():
            continue
        rows = draw_stage(stage, spinner, formatter)
        tmp = path.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        tmp.replace(path)
        done += 1
        print(f"[w{index}] {stage}: {len(rows)} rows", file=sys.stderr, flush=True)
    return index, done, loaded_source_files()


def cmd_census(args) -> None:
    import multiprocessing as mp

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stages = census_stages() if not args.stages else args.stages
    meta_path = out / "_meta.json"
    static = census_inputs_digest(loaded=[])
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    if args.resume and meta.get("static_inputs") != static:
        raise SystemExit("--resume: the census inputs moved since the interrupted run; run without --resume")
    if not args.resume:  # a stale draw must never survive a rerun: every stage is drawn again
        for f in [*out.glob("*.jsonl"), *out.glob("*.tmp")]:
            f.unlink()
    meta_path.write_text(json.dumps({"static_inputs": static, "input_files": meta.get("input_files", [])
                                     if args.resume else []}, indent=1))
    jobs = [(i, args.workers, stages, str(out)) for i in range(args.workers)]
    loaded: set = set(json.loads(meta_path.read_text())["input_files"])
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for index, done, files in pool.imap_unordered(_census_worker, jobs):
            loaded |= set(files)
            print(f"worker {index}: {done} stages drawn", file=sys.stderr)
    meta_path.write_text(json.dumps({
        "stages": len(stages), "seeds": [SEEDS.start, SEEDS.stop - 1], "difficulty": DIFFICULTY,
        "static_inputs": static, "input_files": sorted(loaded),
    }, indent=1))
    if not args.stages:
        cmd_measure(argparse.Namespace(census=str(out)))


def cmd_measure(args) -> None:
    """Measure the raw census into the committed CENSUS_JSON."""
    census = Path(args.census)
    stages = census_stages()
    missing = [s for s in stages if not (census / f"{s}.jsonl").exists()]
    if missing:
        raise SystemExit(f"the census lacks {len(missing)} stage(s), e.g. {missing[:5]}: run `census`")
    meta = json.loads((census / "_meta.json").read_text()) if (census / "_meta.json").exists() else {}
    loaded = list(meta.get("input_files") or [])
    if not loaded:
        raise SystemExit("the census has no recorded input_files (_meta.json): run `census`")
    lanes = {}
    for stage in stages:
        draws = load_census(stage, census)
        lanes[stage] = lane_counts(draws)
        lanes[stage]["_stage"].update(oracle_counts(stage, draws))
    pairs, conflicts, within = census_pairs(stages, census)
    data = {"version": CENSUS_VERSION, "inputs": census_inputs_digest(loaded), "input_files": loaded,
            "seeds": [SEEDS.start, SEEDS.stop - 1], "cert_seeds": [CERT_SEEDS.start, CERT_SEEDS.stop - 1],
            "difficulty": DIFFICULTY, "stages": stages, "lanes": lanes, "pairs": pairs, "conflicts": conflicts,
            "within": within}
    CENSUS_JSON.write_text(census_json_text(data))
    print(f"wrote {CENSUS_JSON.relative_to(ROOT)}: {len(stages)} stages, "
          f"{sum(len(v) - 1 for v in lanes.values())} lanes, {len(pairs)} overlapping pairs, "
          f"{len(conflicts)} conflicting pairs, {len(within)} stages with an internal conflict")


def census_json_text(data: dict) -> str:
    """The committed census as JSON with one line per stage, pair or conflict, so a regeneration diffs by line."""
    dump = lambda v: json.dumps(v, ensure_ascii=False, sort_keys=True)  # noqa: E731
    lines = ["{"]
    lines += [f"{dump(k)}: {dump(data[k])}," for k in sorted(data) if k not in ("lanes", "within", "pairs",
                                                                                  "conflicts")]
    for key in ("lanes", "within"):
        items = sorted(data[key].items(), key=lambda kv: stage_key(kv[0]))  # worker order is not stable
        lines.append(f"{dump(key)}: {{")
        lines += [f"{dump(k)}: {dump(v)}" + ("," if i < len(items) - 1 else "") for i, (k, v) in enumerate(items)]
        lines.append("},")
    for key in ("pairs", "conflicts"):
        items = data[key]
        lines.append(f"{dump(key)}: [")
        lines += [dump(v) + ("," if i < len(items) - 1 else "") for i, v in enumerate(items)]
        lines.append("]," if key == "pairs" else "]")
    lines.append("}")
    return "\n".join(lines) + "\n"


def load_census_json(path: Path = CENSUS_JSON) -> dict:
    if not Path(path).exists():
        raise FileNotFoundError(f"no {path}: run `none_ledger.py census`")
    return json.loads(Path(path).read_text())


def load_census(stage: str, census: Path = CENSUS) -> list[dict]:
    path = Path(census) / f"{stage}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"no census for stage {stage}: run `none_ledger.py census` ({path})")
    return [json.loads(line) for line in path.read_text().splitlines() if line]


# ---------------------------------------------------------------------------
# The none rows
# ---------------------------------------------------------------------------

def none_rows():
    """Every `none` coverage row of every family file, in file then row order."""
    from olympiad_data.tool_records.family import family_files, fenced_blocks, parse_coverage

    rows = []
    for path in family_files():
        for block in fenced_blocks(path):
            if block.info == "coverage":
                rows.extend(r for r in parse_coverage(block) if r.status == "none")
    return rows


CITE = re.compile(r"(?:([\w.-]+\.md) )?§8 ([A-Z]+-[A-Za-z0-9]+)")
SEC8_ROW = re.compile(r"^\| (?:\*\*)?([A-Z]+-[A-Za-z0-9.]+)", re.M)


def section8_rows(path: Path) -> dict:
    """Requirement id -> its §8 table line, for one family file (the linter's L78 reading of §8)."""
    text = Path(path).read_text()
    m = re.search(r"^## 8\..*?(?=^## 9\.|\Z)", text, re.S | re.M)
    if not m:
        return {}
    return {mm.group(1): line for line in m.group(0).splitlines() if (mm := SEC8_ROW.match(line))}


def cited_section8(row) -> list[tuple[str, str]]:
    """(id, §8 table line) for every `§8 <id>` the row's note cites, resolved in the cited file."""
    out = []
    for fname, rid in CITE.findall(row.note):
        target = (Path(row.path).parent / fname) if fname else Path(row.path)
        out.append((rid, section8_rows(target).get(rid, "")))
    return out


# ---------------------------------------------------------------------------
# Repair-queue links (D-ids)
# ---------------------------------------------------------------------------

QUEUE_FILES = (
    ".agents/notes/archived/ai-notes/07-29-2026/Deferred-Stage-Repairs/00-repair-queue.md",
    ".agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md",
)
STAGE_ID = r"\d{1,2}(?:\.\d+)+"


def _expand_range(lo: str, hi: str) -> list[str]:
    """`20.1-20.6` -> 20.1..20.6; `2.16.2-2.17.4` -> the two ends only (a cross-substage range is not expanded
    past its ends, so a link is never invented)."""
    a, b = lo.split("."), hi.split(".")
    if len(a) == len(b) and a[:-1] == b[:-1] and int(a[-1]) <= int(b[-1]):
        return [".".join(a[:-1] + [str(k)]) for k in range(int(a[-1]), int(b[-1]) + 1)]
    return [lo, hi]


def queue_entries() -> list[dict]:
    """Every `### D-n` entry of the archived and the live repair queue: id, title, status, and the stage ids its
    `Stages` field names (explicit ids and `a.b-a.c` ranges; band-wide entries name no stage)."""
    entries = []
    for rel in QUEUE_FILES:
        text = (ROOT / rel).read_text()
        for m in re.finditer(r"^### (D-\d+) — (.*?)$(.*?)(?=^### |\Z)", text, re.S | re.M):
            did, title, body = m.group(1), m.group(2).strip(), m.group(3)
            sm = re.search(r"^\**Stages[^:]*:\**\s*(.*?)(?=^\s*$|^\**[A-Z][A-Za-z ]+:\**\s)", body, re.S | re.M)
            field = sm.group(1) if sm else ""
            status = re.search(r"^Status:\s*(\S+)", body, re.M)
            stages: set = set()
            for lo, hi in re.findall(rf"({STAGE_ID})\s*[-–]\s*({STAGE_ID})", field):
                stages.update(_expand_range(lo, hi))
            stages.update(re.findall(STAGE_ID, field))
            entries.append({"id": did, "title": title, "status": status.group(1) if status else "",
                            "stages": stages, "file": rel})
    return entries


def queue_links(stage: str, note: str, entries: list[dict]) -> list[str]:
    """D-ids for a row: the entries whose Stages field names the stage, plus any `D-n` the note cites."""
    ids = {e["id"] for e in entries if stage in e["stages"]}
    ids |= set(re.findall(r"\bD-\d+\b", note))
    return sorted(ids, key=lambda d: int(d[2:]))


# ---------------------------------------------------------------------------
# Measurements over the census (the deciding numbers of a row)
# ---------------------------------------------------------------------------

NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def skeleton(text: str) -> str:
    """A question template with every numeral folded to `#`: the form the question has before its numbers."""
    return re.sub(r"\s+", " ", NUM.sub("#", text)).strip()


def words(text: str) -> str:
    """A question template with every `$...$` math span folded to `$` and every numeral to `#`: its words only
    (the template group of STYLE §5.3, which the family files quote as `For $, $, recover $ ...`)."""
    return skeleton(re.sub(r"\$[^$]*\$", "$", text))


def _norm(text: str) -> str:
    from olympiad_data.core.text_norm import fold_dashes

    text = fold_dashes(text).replace("$", "").replace("\\,", "").replace("\\!", "")
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)  # thousands commas
    return re.sub(r"\s+", "", text)


def _numbers(text: str) -> set:
    """The numerals of a text, sign dropped, thousands commas removed (`−1,000` -> `1000`)."""
    return {n.rstrip(".") for n in re.findall(r"\d+(?:\.\d+)?", _norm(text))}


def answer_printed(question: str, answer: str) -> bool:
    """The copy measure (evidence, not a verdict): every numeral of the answer, sign dropped, is a numeral of the
    question (the family files' `nums_subset`); an answer with no numeral is printed when its text, labels
    (`name=`) stripped, occurs in the question. A lookup over a small printed table also passes, which is why a
    lane-local row flagged by it is checked by hand."""
    nums = _numbers(answer)
    if nums:
        return nums <= _numbers(question)
    q = _norm(question)
    fields = [f.split("=", 1)[-1] for f in re.split(r"[;,]", _norm(answer)) if f]
    return bool(fields) and all(f and f in q for f in fields)


EXAMPLE_CHARS = 240


# ---------------------------------------------------------------------------
# DSL measures over the trace and the answer (Q-DSL audit, 2026-11-06)
# ---------------------------------------------------------------------------

_DASHES = "\u2212\u2012\u2013\u2014\u2010\u2011"
_FRAC = re.compile(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}")
_DECIMAL = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)")
# a slash fraction of two numerals that no `/` (or `/-`) precedes: an atom tighter than ÷ and ×
_SLASH_FRACTION = re.compile(r"(?<![\d.)/])(?<!/-)(?<!/ )(?<!/ -)(\d+(?:\.\d+)?)/(\d+(?:\.\d+)?)")
_SEGMENT = re.compile(r",\s+|;|→|⇒|\band\b|\\quad|\s{2,}")


def numeric_value(expr: str):
    """The exact value of a pure numeric expression (Fractions), "DIV0", or None when the text is not pure
    arithmetic. Ported from the Q-DSL audit (`ignored/spec03/audit/q-dsl/tools/common.py`, `ev`/`to_py`): LaTeX
    fractions, ×·÷, thousands commas, powers up to 400; juxtaposed numbers are not arithmetic. One reading rule
    differs from the port: a slash fraction of two numerals binds tighter than ÷ and × (`5/6 ÷ 1/2 = 5/6 × 2`, the
    band-3 form, and `3,465÷99/100`), except right after a `/`, where `/` chains left to right (`1/4/15` is
    (1/4)/15, `(3/50)/3/2` is ((3/50)/3)/2: the missing-parentheses lines Q-DSL W1 names)."""
    import ast
    from fractions import Fraction

    text = expr.strip().strip("$").strip()
    if not text:
        return None
    for d in _DASHES:
        text = text.replace(d, "-")
    for _ in range(3):
        text = _FRAC.sub(r"((\1)/(\2))", text)
    text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)  # thousands commas, before the fraction atoms
    text = _SLASH_FRACTION.sub(r"(\1/\2)", text)  # before ÷ becomes `/`, so `÷ 1/2` is an atom
    for a, b in (("\\left", ""), ("\\right", ""), ("\\cdot", "*"), ("\\times", "*"), ("×", "*"), ("·", "*"),
                 ("÷", "/"), ("\\div", "/"), ("\\,", ""), ("\\ ", ""), ("{", "("), ("}", ")"), ("^", "**")):
        text = text.replace(a, b)
    if not re.fullmatch(r"[0-9.+\-*/() ]+", text) or not re.search(r"\d", text) or re.search(r"\d\s+\d", text):
        return None
    py = _DECIMAL.sub(r"F('\1')", text)
    try:
        tree = ast.parse(py, mode="eval")
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            right = node.right
            if not (isinstance(right, ast.Call) and right.args and isinstance(right.args[0], ast.Constant)):
                return None
            if abs(Fraction(right.args[0].value)) > 400:
                return None
    try:
        value = eval(compile(tree, "<census>", "eval"), {"F": Fraction, "__builtins__": {}})  # noqa: S307
    except ZeroDivisionError:
        return "DIV0"
    except Exception:  # noqa: BLE001  not arithmetic after all
        return None
    return Fraction(value) if isinstance(value, (int, Fraction)) else None


def false_equalities(lines: list[str]) -> tuple[int, list[dict]]:
    """(equalities checked, the false ones) over the DSL trace lines. Ported from the Q-DSL audit's
    `inline_check.py`: a line with ≈, ≡, mod, % or == is skipped (a congruence or an approximation); a line splits
    into clauses on ", " ";" "→" "⇒" " and " "\\quad" and runs of spaces; a clause drops a leading `label:`;
    adjacent `=`-separated pieces that are both pure arithmetic must have the same exact value."""
    checked, bad = 0, []
    for line in lines:
        text = re.sub(r"^\s*[a-z_]+:\s*", "", str(line).strip()).replace("$", "")
        if any(mark in text for mark in ("≈", "≡", "mod", "%", "==")):
            continue
        for seg in _SEGMENT.split(text):
            if ":" in seg.split("=")[0]:
                seg = re.sub(r"^[^=]*:\s*", "", seg)
            values = [numeric_value(piece) for piece in seg.split("=")]
            for a, b in zip(values, values[1:]):
                if a is None or b is None or "DIV0" in (a, b):
                    continue
                checked += 1
                if a != b:
                    bad.append({"line": str(line)[:EXAMPLE_CHARS], "a": str(a), "b": str(b)})
    return checked, bad


def dsl_instance(draw: dict) -> str:
    """One DSL instance: W-D83's `instance_key` body over the census draw (`tool_records.instances`: one-letter
    names renamed by first appearance; the answer as written)."""
    from olympiad_data.tool_records.instances import canonical_names

    return canonical_names("\n".join(draw.get("s") or [])) + "\0" + draw["a"]


# a solved congruence of one unknown (`x≡8 mod 18`, not the rule `V·k≡0 (mod 2)`), or a residue (`8 mod 6=2`)
_CONGRUENCE = re.compile(r"(?<![\w)·*^²])[A-Za-z]\s*(?:≡|==)\s*-?\d+\s*\(?\s*\\?b?mod\s*\d+"
                         r"|(?<![\w)·*^])\d+\s*\\?b?mod\s*\d+\s*=\s*-?\d+")


def computed_line(line: str) -> bool:
    """The line computes a value from numerals: a pure-arithmetic piece with an operator next to `=`
    (`\\det=4·14−6·6=20`), or a numeric congruence (`x≡8 mod 18`, `8 mod 6=2`). A formula (`D = b^2 − 4ac`) or a
    convention (`modulus=2; residues={0,1}`) is not one."""
    text = re.sub(r"^\s*[a-z_]+:\s*", "", str(line).strip()).replace("$", "")
    if _CONGRUENCE.search(text):
        return True
    for seg in _SEGMENT.split(text):
        pieces = seg.split("=")
        for a, b in zip(pieces, pieces[1:]):
            if re.search(r"[-+*/·×÷−^]", a.strip().lstrip("−-")) and numeric_value(a) not in (None, "DIV0") \
                    and numeric_value(b) not in (None, "DIV0"):
                return True
    return False


def _copy_norm(text: str) -> str:
    """Minus signs and dashes folded to `-`; spaces kept (they mark token edges)."""
    for d in _DASHES:
        text = text.replace(d, "-")
    return text


_WORD = "0-9A-Za-z_."


def _shows(q: str, value: str) -> bool:
    """`value` occurs in the question as a whole token, spaces inside it ignored (`x = 5` shows `x=5`): not inside
    a longer number or word (`1` is not shown by `10` or `1,000`, `4` not by `6.82`, `compact` not by
    `not_compact`)."""
    chars = [c for c in value if not c.isspace()]
    if not chars:
        return False
    pattern = r"\s*".join(re.escape(c) for c in chars)
    head = rf"(?<![{_WORD}])" if re.match(rf"[{_WORD}]", chars[0]) else ""
    tail = r"(?![0-9A-Za-z_]|[.,][0-9])" if re.match(rf"[{_WORD}]", chars[-1]) else ""
    return re.search(head + pattern + tail, q) is not None


def verbatim_copy(question: str, answer: str, others: frozenset = frozenset()) -> bool:
    """The answer, or its value with a leading `name=` label stripped (two characters or more), occurs in the
    question as a whole token (minus signs folded, spaces dropped), and no other answer of the stage does: a
    question that shows two of the stage's answers is a menu (`possible or not possible`, the least element of a
    listed set), where copying needs the choice the stage teaches. The `leak`/`value_leak` measure of
    `scripts/audit_trace_quality.py` with those two corrections; its stage anchor is 0.50 (`LEAK_HI`)."""
    q = _copy_norm(question)
    m = re.match(r"^([A-Za-z_][A-Za-z_0-9]*)\s*=\s*(.+)$", answer.strip(), re.S)
    value = _copy_norm(m.group(2).strip()) if m else ""
    if not (_shows(q, _copy_norm(answer.strip())) or (len(value.replace(" ", "")) >= 2 and _shows(q, value))):
        return False
    return not any(_shows(q, _copy_norm(o.strip())) for o in others if o.strip() != answer.strip())


def _linear(expr: str, var: str):
    """(coefficient, constant) of a linear expression in `var` written as the 6.16 generators print it."""
    from fractions import Fraction

    text = expr.replace(" ", "")
    for d in _DASHES:
        text = text.replace(d, "-")
    coef, const = Fraction(0), Fraction(0)
    for sign, body in re.findall(r"([+-]?)([^+-]+)", text):
        k = -1 if sign == "-" else 1
        if body.endswith(var):
            c = body[: -len(var)]
            coef += k * (Fraction(c) if c else 1)
        else:
            const += k * Fraction(body.replace(",", ""))
    return coef, const


def piecewise_solutions(question: str):
    """Every solution of `f(v) = {p(v), v < c; q(v), v ≥ c}`, `f(v) = k` (6.16.2), as a sorted list of Fractions,
    or None when the question does not parse. Each linear branch is solved exactly and kept only in its domain."""
    from fractions import Fraction

    m = re.search(r"\{(.+?),\s*([a-z])\s*<\s*([^;]+);\s*(.+?),\s*[a-z]\s*≥\s*([^}]+)\}.*?=\s*([^$]+)\$\s*"
                  r"(?:[^$]*)$", question)
    m = m or re.search(r"\{(.+?),\s*([a-z])\s*<\s*([^;]+);\s*(.+?),\s*[a-z]\s*≥\s*([^}]+)\}\$,\s*\$f\([a-z]\)\s*=\s*"
                       r"([^$]+)\$", question)
    if not m:
        return None
    try:
        left, var, cut, right, _cut2, k = m.groups()
        fold = lambda t: Fraction(t.strip().replace(",", "").translate({ord(d): "-" for d in _DASHES}))  # noqa
        cut_v, k_v = fold(cut), fold(k)
        out = []
        for expr, inside in ((left, lambda x: x < cut_v), (right, lambda x: x >= cut_v)):
            a, b = _linear(expr, var)
            if a != 0:
                x = (k_v - b) / a
                if inside(x):
                    out.append(x)
        return sorted(out)
    except (ValueError, ZeroDivisionError):
        return None


def _answer_values(answer: str):
    from fractions import Fraction

    text = answer.translate({ord(d): "-" for d in _DASHES}).replace(" ", "").replace("\\text{or}", "or")
    parts = [p for p in re.split(r",(?!\d{3}(?!\d))|or|;", text) if p]
    try:
        return sorted(Fraction(p.split("=", 1)[-1].replace(",", "")) for p in parts)
    except (ValueError, ZeroDivisionError):
        return None


# An independent answer oracle per stage: question -> the full answer set (None = cannot parse). A draw whose DSL
# answer set differs is a wrong or incomplete answer (class `wrong_answer`). Add one when an audit proves a stage's
# answers wrong; it stays as a regression guard after the fix.
ANSWER_ORACLES: dict = {
    "6.16.2": piecewise_solutions,  # D-56: the answer drops a second solution (Q-DSL W1)
}


def oracle_counts(stage: str, every: list[dict]) -> dict:
    """For a stage with an ANSWER_ORACLES entry: draws the oracle parsed (`or_n`), draws whose DSL answer set is not
    the oracle's (`or_bad_n`), and the first such draw."""
    oracle = ANSWER_ORACLES.get(stage)
    if oracle is None:
        return {}
    out = {"or_n": 0, "or_bad_n": 0}
    for d in every:
        if "error" in d:
            continue
        truth = oracle(d["q"])
        if truth is None:
            continue
        out["or_n"] += 1
        given = _answer_values(d["a"])
        if given != truth:
            out["or_bad_n"] += 1
            out.setdefault("or_ex", {"seed": d["seed"], "q": d["q"][:EXAMPLE_CHARS], "a": d["a"][:120],
                                     "truth": ", ".join(str(x) for x in truth)})
    return out


def lane_counts(every: list[dict]) -> dict:
    """Per lane of one stage's census draws, integer counts only (so the committed file is exact): draws, distinct
    answers, the modal answer and its count, draws whose answer the question prints (`copy_n`), draws whose form
    (numerals folded) pairs with one answer in the stage (`wording_n`), draws whose words (math spans and numerals
    folded) pair with one answer over 3 or more distinct questions (`template_n`), draws whose form occurs once,
    distinct forms and instances, and the first draw as an example."""
    draws = [d for d in every if "error" not in d]
    form_answers: dict = collections.defaultdict(set)
    form_count: collections.Counter = collections.Counter()
    word_answers: dict = collections.defaultdict(set)
    word_questions: dict = collections.defaultdict(set)
    for d in draws:
        text = d["t"] or d["q"]
        form_answers[skeleton(text)].add(d["a"])
        form_count[skeleton(text)] += 1
        word_answers[words(text)].add(d["a"])
        word_questions[words(text)].add(d["q"])

    def template_fixed(d: dict) -> bool:
        """A template, not one repeated instance, fixes the answer."""
        w = words(d["t"] or d["q"])
        return len(word_answers[w]) == 1 and len(word_questions[w]) >= 3

    def decided(d: dict) -> bool:
        """The question's form (numerals folded) never pairs with another answer in the stage. A form drawn once
        cannot show that, so its words (math spans folded) decide it."""
        text = d["t"] or d["q"]
        form = skeleton(text)
        if len(form_answers[form]) != 1:
            return False
        return form_count[form] >= 2 or len(word_answers[words(text)]) == 1

    lanes: dict = {}
    for d in draws:
        lanes.setdefault(d["lane"], []).append(d)
    stage = {"draws": len(draws), "errors": len(every) - len(draws)}
    # constant data (maintainer ruling 1, 2026-11-06, D-83): the distinct DSL instances, W-D83's definition (the trace
    # with one-letter names renamed by first appearance, plus the answer as written) ...
    stage["dsl_inst"] = len({dsl_instance(d) for d in draws})
    # ... and the computed trace lines every draw prints alike (28.7's CRT leaf `x≡8 mod 18` beside a varying B)
    common = None
    for d in draws:
        lines = {line for line in (d.get("s") or []) if computed_line(line)}
        common = lines if common is None else common & lines
    stage["const_calc"] = sorted(common or [])[:3]
    answers = frozenset(d["a"] for d in draws)
    stage["vcopy_n"] = sum(verbatim_copy(d["q"], d["a"], answers) for d in draws)
    fe_rows = []
    for d in draws:
        _checked, bad = false_equalities(d.get("s") or [])
        if bad:
            fe_rows.append((d, bad[0]))
    stage["fe_n"] = len(fe_rows)
    stage["fe_lines"] = len({b["line"] for _, b in fe_rows})
    if fe_rows:
        d, b = fe_rows[0]
        stage["fe_ex"] = {"seed": d["seed"], "line": b["line"], "a": b["a"], "b": b["b"]}
    certs = [d for d in every if "cert" in d]
    stage["cert_n"] = len(certs)
    stage["cert_fail_n"] = sum(d["cert"] != "ok" for d in certs)
    if stage["cert_fail_n"]:
        stage["cert_ex"] = next(d["cert"] for d in certs if d["cert"] != "ok")[:EXAMPLE_CHARS]
    out = {"_stage": stage}
    for lane, ds in lanes.items():
        answers = collections.Counter(d["a"] for d in ds)
        top_n = max(answers.values())
        top = min(a for a, n in answers.items() if n == top_n)
        keys = [skeleton(d["t"] or d["q"]) for d in ds]
        out[lane] = {
            "n": len(ds), "k": len(answers), "top": top[:EXAMPLE_CHARS], "top_n": top_n,
            "copy_n": sum(answer_printed(d["q"], d["a"]) for d in ds),
            "wording_n": sum(1 for d in ds if decided(d)),
            "template_n": sum(1 for d in ds if template_fixed(d)),
            "alone_n": sum(1 for k in keys if form_count[k] == 1),
            "templates": len(set(keys)),
            "instances": len({(tuple(NUM.findall(d["q"])), d["a"]) for d in ds}),
            "example": {"seed": ds[0]["seed"], "q": ds[0]["q"][:EXAMPLE_CHARS], "a": ds[0]["a"][:EXAMPLE_CHARS]},
        }
    return out


def stage_measures(stage: str, data: dict) -> dict:
    """The lane measures of `stage` from the committed census, as shares."""
    if stage not in data["lanes"]:
        raise LookupError(f"stage {stage} is not in the census ({CENSUS_JSON.name}): is it registered in bands 2-84?")
    counts = data["lanes"][stage]
    total = counts["_stage"]["draws"]
    out = {"_stage": dict(counts["_stage"])}
    for lane, c in counts.items():
        if lane == "_stage":
            continue
        n = c["n"]
        out[lane] = {
            "n": n, "share": n / max(1, total), "k": c["k"], "top": c["top"], "top_share": c["top_n"] / n,
            "copy": c["copy_n"] / n, "wording": c["wording_n"] / n, "template": c["template_n"] / n,
            "alone": c["alone_n"] / n, "templates": c["templates"], "instances": c["instances"],
            "example": c["example"],
        }
    return out


# ---------------------------------------------------------------------------
# Classes and rules
# ---------------------------------------------------------------------------

# The closed class set. `True` = the reason breaks the pretraining contract for the old stage's DSL trace (the
# stage is held out of every DSL phase); `False` = a lane-local reason that leaves the DSL trace sound.
CLASSES: dict = {
    "tool_label": (False, "the row's rule class is `constant`, but no DSL measure confirms it: the DSL lane's one "
                          "answer is a verdict the data decides (no template fixes it, several instances, no `flags` "
                          "break, the stage above the instance floor, no hand reading of a constant part), so the "
                          "constant is the tool record's label (Q-DSL W8; `dsl_confirms_constant`)"),
    "copy": (True, "copy or leak: the answer is a value the question prints, or a restatement of printed numbers "
                   "with nothing computed (an identity instance: a 0 rate, a 0 slope, a scale 1, a full turn)"),
    "constant": (True, "constant label, value or status: the lane answers one value on every draw, or the "
                       "question's form decides the answer (a template word, a theorem name, a fixture, a kernel "
                       "status), so no number of the question is read"),
    "unstated": (True, "unstated rule or non-unique answer: the question admits another answer or trace (a "
                       "tie-break, a sign, a root, a reading order), names no target or object, hides a "
                       "parameter, or has a vacuous premise"),
    "unasked": (True, "unasked field: the answer adds a field the question does not ask for"),
    "mismatch": (True, "the DSL answer does not answer the question as written: a wrong value, another target, an "
                       "asked part missing, or an object that cannot exist"),
    "meta": (True, "meta answer: a route, theorem, method or construction name; selection is RL's job "
                   "(root CLAUDE.md, the pretraining contract)"),
    "reader": (False, "reader gap: the transcriber cannot read the question's data; the DSL is not at fault"),
    "lean_cannot": (False, "Lean cannot state the answer (total functions, a type error, a spelling no statement "
                           "pins); the DSL answer varies with the instance"),
    "comparator": (False, "no comparator type reads the answer's form (a condition, written precision); the DSL "
                          "answer is computed"),
    "cap": (False, "band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the DSL pass teaches the arithmetic"),
    "tool_structure": (False, "a tool-format limit: lane-block or slot structure, or an op or library call the "
                              "compiler lacks"),
    "branch": (False, "a constant-answer lane whose question form is shared with other answers of the stage, so "
                      "the instance decides (STYLE §6.3: constant is judged over the template group)"),
    "claim_echo": (False, "the answer equals a given because the stage's theorem is an equality; the archived "
                          "rulings keep 9.2's claim-echo as deliberate"),
    "not_built": (False, "no tool record built yet (pilot scope); the row claims no defect and the census checks "
                         "show none"),
    "duplicate_row": (False, "the row names its stage a duplicate of another stage; the hold, if any, comes from "
                             "the measured duplicate groups (§6), not from the row"),
    "other": (False, "other, with the reason in the row"),
}
BREAKS = tuple(c for c, (b, _) in CLASSES.items() if b)
DUPLICATE = "duplicate"  # the L5 holdout class: 'duplicate of <stage>'


@dataclass(frozen=True)
class Rule:
    cls: str
    why: str
    stage: str  # regex, full match on the stage id
    lane: str = ".*"  # regex, full match on the lane
    tool: str | None = None
    note: str | None = None  # regex, searched in the note

    def matches(self, row) -> bool:
        return bool(
            re.fullmatch(self.stage, row.stage)
            and re.fullmatch(self.lane, row.lane)
            and (self.tool is None or row.tool == self.tool)
            and (self.note is None or re.search(self.note, row.note))
        )


R = Rule
# First match wins. Each rule was written from the row notes, the cited §8 rows and the linked D-entries, read in
# full, and checked against the census (`ledger` flags a row whose measurements contradict its class; every flag
# is resolved below or in ACCEPTED).
RULES: list = [
    # band 2
    R("cap", "every draw has an operand over the one-step cap (W1)", r"2\..*", note=r"one-step cap"),
    # band 5
    R("copy", "the boundary is the stated number's negative on every draw (§8 B-4 LEAK); the sqrt lanes also answer "
              "the allowed set to 'excluded inputs' (D-36)",
      "5.11.3", r"func_domain_(simple_boundary|simple_positive|simple_negative|sqrt_positive|sqrt_negative)"),
    R("comparator", "a condition with ± that no comparator type reads (§8 B-2); the excluded values ±√c are computed",
      "5.11.3", r"func_domain_squared_(small|boundary)"),
    R("constant", "`√(z + 0)` answers `<letter> ≥ 0` on every draw, one answer per letter (§8 B-3)", "5.11.3",
      "func_domain_sqrt_zero"),
    R("copy", "slope 0: the answer is the y0 the question states (§8 B-6)", "5.10.3", "write_line_zero_slope"),
    R("constant", "two horizontal lines: every draw answers parallel (§8 B-7)", "5.10.4", "parallel_zero_slope"),
    # band 6
    R("constant", "`log_b 1` and `log_b b` answer 0 and 1; the question prints the lane slug (`log-one`) (§8 B-9)",
      r"6\.10\.[123]", "log_one|log_base"),
    R("copy", "`abs(x − c) = 0` and `abs(x) = c` answer the stated number and its negative (§8 B-3)", "6.12.2",
      "zero_radius|center_zero"),
    R("copy", "`abs(x) < c` and `abs(x) > c` answer the stated number and its negative (§8 B-4)", "6.12.3",
      ".*_center_zero"),
    R("constant", "`b^x = 1`, `b`, `1/b` answer 0, 1, −1 by the wording (§8 B-6)", "6.10.4"),
    R("constant", "the right side is 1 on every draw, so the answer is √(1) (§8 B-2)", "6.13.2", "literal_root_unit"),
    R("copy", "a 0% change or a 0% mixture: the answer copies the stated value (§8 B-2)", "6.21.1",
      "model_percent_zero_rate|model_mixture_zero_percent"),
    R("constant", "one instance, `99 h and 100 h` -> `9,900/199`, on every draw (§8 B-2)", "6.21.1",
      "model_work_boundary_pair"),
    R("copy", "r = 0% or t = 0: the answer copies P (§8 B-6)", "6.21.2"),
    R("unstated", "the answer is rounded to 3 significant figures, which the question never states (D-35 c)",
      "6.22.1"),
    R("comparator", "the written precision is the answer (`100.00`, `3 × 10^2`); no comparator type reads it "
                    "(D-35 d, NOT-A-VALUE)", "6.22.2"),
    R("copy", "r = 1: every answer is the listed first term (§8 B-2)", "6.15.3", "geom_ratio_one"),
    # bands 7-8
    R("copy", "the surviving root is a question number: every answer number is a question number (§8 B-2)", "7.2"),
    R("copy", "the question writes the maximum k (`k − (x − h)²`) (§8 B-4)", "7.5"),
    R("copy", "the case boundary is the negative of a question number, as 5.11.3 (§8 B-6); also a case split no "
              "comparator type reads", "7.6"),
    R("constant", "gcd(n + k, n + k + 1) = 1 on every draw", "8.3"),
    # band 9
    R("constant", "one instance, 60° fixed by the theorem (§8 B-3)", r"9\.[13]",
      "equiangular_check|equilateral_boundary"),
    R("constant", "one instance, a right angle carried to m (§8 B-3)", "9.2", "perpendicular_transversal"),
    R("meta", "the answer is the construction label `parallel line` on every draw (§8 B-8)", "9.2",
      "construct_parallel_copy"),
    R("constant", "one instance: segments 1 and 100, altitude 10 (§8 B-3)", "9.4"),
    R("constant", "one instance (30°, 45°, 105°) and one answer (§8 B-3)", "9.7"),
    R("constant", "one triangle (999, 1,000, 1,001), answer 1,500√83,333 on every draw (§8 B-3)", "9.8"),
    # band 10
    R("constant", "the arc is always a semicircle: 90° on every draw (§8 B-2)", "10.1"),
    R("copy", "three equal segments stated, or PA = PC = 1: the answer is a given (§8 B-3)", "10.4"),
    R("constant", "one instance: 10 (PA = 1, PB = 100) or 25 (PT = 10, PA = 4) (§8 B-5)", "10.5"),
    R("claim_echo", "tangents from one point are equal: the question states PA and asks PB, as 9.2 (§8 B-8)",
      "10.6", "construct_radius_check|equal_tangent_boundary"),
    R("constant", "the verdict label compares two stated lengths that always differ (§8 B-9)", "10.6",
      "reject_different_points|reject_secant_pair"),
    R("copy", "`1·n = 1·x`: the answer is the given factor (§8 B-10)", "10.7", "unit_power_boundary"),
    R("constant", "`3·5 = 2x`: 15/2 on every draw (§8 B-10)", "10.7", "fractional_power_segment"),
    R("meta", "the construction label `line PQ` on every draw (§8 B-11)", "10.7", "construct_radical_axis"),
    R("constant", "one instance: 50° (arcs 180°, 80°) or 1° (arcs 358°, 356°, no figure) (§8 B-1, B-2)", "10.8"),
    R("copy", "the endpoints `(−r,0), (r,0)` restate the given radius (§8 B-4)", "10.9"),
    R("constant", "a unit-gate label (`reject_…`) on every draw, a DSL convention, not a claim (§8 B-7)",
      r"10\.1[01]"),
    R("constant", "one value on every draw: 0 (sin of an axis angle, a full turn), 1 (sin² + cos²), `true` "
                  "(1 + tan² = sec²) (§8 B-1)", "10.12",
      "sin_zero_axis|coterminal_full_turn|identity_unit_circle|identity_tan_sec"),
    R("constant", "`undefined` on every draw from 2 instances (π/2, 3π/2); the form decides it (census); Lean "
                  "cannot state it either (§8 B-2)", "10.12", "tan_undefined_pi_half"),
    R("constant", "a zero angle: 0 on every draw (§8 B-1)", "10.13", "arc_length_zero"),
    R("constant", "`undefined` on every draw (a vertical line); Lean cannot state it either (§8 B-2)", "10.13",
      "slope_angle_vertical"),
    # band 11
    R("meta", "the answer names a theorem (§8 B-3)", "11.14"),
    R("constant", "∅ on every draw (§8 B-5)", "11.17", "interval_empty"),
    R("lean_cannot", "an equation answer: every equivalent equation proves (§8 B-6)", "11.17", "locus_circle"),
    R("copy", "`the locus y=5` answers `y=5` (§8 B-5)", "11.17", "locus_line"),
    R("lean_cannot", "the false outcome is a type error in Lean (§8 B-4); the verdict varies (true/false)", "11.17",
      "real_membership|rn_membership_gate"),
    R("copy", "Re or Im of a printed a ± bi (§8 B-5)", "11.18"),
    R("constant", "`true` on every draw: the inequality is a theorem (§8 B-8)", "11.19", "cauchy_schwarz_check"),
    R("constant", "`undefined` on every draw for v = 0; Lean cannot state it either (§8 B-8)", "11.19",
      "projection_zero_reject"),
    R("constant", "one constant label (a precondition, a method, a check name) on every draw (§8 B-5)",
      r"11\.(1|2|8|9|10|13)",
      "ceva_reject_sideline_precondition|menelaus_reject_noncollinear_precondition|"
      "reject_missing_cyclic_precondition|square_ptolemy_check|midpoint_precondition_branch|equal_mass_boundary|"
      "reject_zero_mass|reject_zero_side"),
    R("constant", "BD = DC and CE = EA: AF/FB = 1 on every draw (§8 B-3)", "11.1", "ceva_unit_ratio_boundary"),
    R("mismatch", "the premise has no figure (D, E midpoints, DE ∥ AB, no F), yet the answer is 1 (§8 B-4)",
      "11.2", "menelaus_unit_boundary"),
    R("claim_echo", "the diagonals of a rectangle are equal: the question states AC and asks BD, as 9.2 (§8 B-7)",
      "11.8", "rectangle_diagonal"),
    R("constant", "the question states G is off every median, so the label is fixed by the wording (§8 B-6)",
      "11.3"),
    R("unstated", "every positive multiple of the masses is compatible; the answer picks one (§8 B-8)", "11.10",
      "recover_masses"),
    R("constant", "one label: the verdict compares two stated ratios that always differ (§8 B-9)", "11.10",
      "reject_unbalanced_ratio"),
    R("meta", "a construction label on every draw (§8 B-5)", "11.13", "construct_bisector"),
    R("constant", "two lines through the origin: (0, 0) on every draw (§8 B-5)", "11.4", "origin_boundary_case"),
    R("copy", "x = a and y = b give (a, b) (§8 B-4)", "11.4", "vertical_horizontal_intersection"),
    R("copy", "rotation by 2π returns P; z = 1 makes w the stated unit (§8 B-4)", "11.6",
      "rotate_360|complex_unit_rotation"),
    R("meta", "a method label on every draw (§8 B-6)", r"11\.(6|11)",
      "reject_nonorigin_rotation|reject_unmatched_centers"),
    R("copy", "k = 1 is stated, so OX' = OX (§8 B-4)", "11.11", "identity_scale"),
    R("constant", "one `reject` label on every draw (r = 0, R < 0, the center); Lean cannot state it either (§8 B-7)",
      r"11\.1[12]", "reject_zero_radius|reject_negative_radius|reject_zero_center"),
    R("constant", "OP = R stated: P' = P on every draw (§8 B-8)", "11.12", "fixed_point"),
    R("meta", "a construction label on every draw (§8 B-6)", "11.15"),
    # bands 12-14
    R("copy", "the case boundary is a question number on every draw (§8 B-1); also a case split", "12.5"),
    R("constant", "the printed shape decides the degree on 400/400 draws (§8 B-2)", "13.14"),
    R("meta", "the answer starts with a route name (sq_nonneg, engel, am_gm) the question asks to choose (§8 B-3)",
      "13.16"),
    R("meta", "the answer starts with a move name (table_lookup, iterate_base) (§8 B-3)", "14.16"),
    R("branch", "not built; the census: 0 on every draw, but the form `find f(#)` is shared with lanes that answer "
                "otherwise, so the asked point 0 decides (STYLE §6.3)", "14.4", "zero_from_additivity"),
    R("claim_echo", "not built; the census: an odd function, f(−a) = −f(a), the answer is the negated given, as 9.2",
      "14.4", "odd_function_negation"),
    R("branch", "not built; the census: 0 on every draw, but the form `f(1)=#` is shared with lanes that answer "
                "otherwise, so f(1) = 0 decides (STYLE §6.3)", "14.5", "zero_solution_degeneracy"),
    R("constant", "not built; the census: f(0) = 1 on every draw and the form decides it", "14.5", "nonzero_f0_forced"),
    R("constant", "not built; the census: `undefined` on every draw and the form decides it", "14.7",
      "domain_gap_reject"),
    R("constant", "not built; the census: each degenerate verdict has its own templates (`Given the conflicting "
                  "data`, `reported to satisfy both` -> `no affine solution`; `measured twice`, `Given only` -> "
                  "`not unique`), so the wording decides the verdict on 77 of 191 draws (D-16 class)", "14.8",
      "affine_degeneracy_branch"),
    R("not_built", "not built in the H4 pilot; the row claims no defect", r"14\.[1-8]", note=r"not built in the H4"),
    # band 15
    R("tool_structure", "maintainer ruling 2026-09-29: the box count is the number of letters; no slot counts letters",
      "15.12"),
    R("tool_structure", "three closed forms in one lane, one lane block holds one body template; complementary "
                        "exclude predicates do not partition admission", "15.15"),
    # bands 16 and 23
    R("unstated", "the x ≤ y tie-break between two representations is not stated (§8 B-1, B-10; D-25 b)", "16.1|16.8"),
    R("constant", "one label on every draw over private templates (§8 B-2, B-3, B-6, B-7, B-8, B-9)",
      r"16\.(2|4|5|6|7)"),
    R("branch", "n = 1 drawn in all 6 templates of phi_tau_sigma: the instance decides (§8 B-A1)", "16.12|23.4",
      "n_equals_one"),
    R("tool_structure", "the op compiler declares no assumptions on the question's letters, so `solve` prints the "
                        "negative branch", "23.14"),
    R("copy", "the answer is the prime or the residue the question states (§8 B-E5; D-25 e)", "23.10",
      "prime_3_mod4_obstruct|residue_sum_obstruct"),
    R("constant", "the modulus 4 fixes the answer 3 on every m = 4 draw (56/109) (D-79)", "23.10", "obstruct"),
    R("meta", "a route name fixed by the `task=` field (§8 B-R1)", "16.18"),
    R("unstated", "a vacuous premise: x² = p·y² has no positive solution, so every y' proves (§8 B-R2; D-25 c)",
      "23.7"),
    # band 18
    R("unstated", "several valid build orders; an index tie-break the question does not state (§8 B-2)", "18.2",
      "branch_merge_dependency_graph|diamond_dependency_graph"),
    R("reader", "lemma names L1..L6 in prose, no math span; Lean states the one build order (§8 B-5)", "18.2",
      "chain_dependency_graph"),
    R("copy", "the answer names the one proposed edge the question states (§8 B-3)", "18.2",
      "cycle_reject_dependency_graph"),
    R("copy", "the answer is {0, …, m − 1} of the one stated m; 4 instances (§8 B-4)", r"18\.(7|10|16)"),
    # band 19
    R("unstated", "the question names no target (the gap, the angle, AB²) (§8 B-12; D-87)", r"19\.1[136]"),
    R("copy", "the stated codomain, or the residue range of the stated m (§8 B-12; D-87)", r"19\.1[25]"),
    # band 20
    R("constant", "R(3,3) = 6 on every draw; no numeral in any template (§8 B-0)", "20.7"),
    R("unstated", "no template asks for a count: the question names a topic, not a problem (§8 B-1; D-37)",
      r"20\.\d+"),
    # bands 21-22
    R("mismatch", "the question asks for a construction or a membership check; the answer is the given angle mod "
                  "180° (§8 B-4)", "21.7"),
    R("mismatch", "the answer (a − b)² is twice the gap of the inequality the question writes (§8 B-1; D-85)",
      "22.1"),
    R("mismatch", "the question asks for the gap and its witness; the answer is the gap alone (§8 B-3; D-85)",
      "22.5"),
    R("unstated", "the question omits the object its answer needs (the inequality, the function, the slope, the "
                  "reduction, the modulus) (§8 B-2, B-4..B-10; D-85)", r"22\.(4|6|7|8|9|10|11|12)"),
    # bands 24-27
    R("mismatch", "the answer is the negated target, false under the question's own hypothesis (§8 B-11)", "24.9"),
    R("tool_structure", "3-5 hypotheses in any order with per-draw names: no lane template states every draw; the "
                        "fix is a binder-list slot (§8 B-33)", "25.2"),
    R("lean_cannot", "the answer is an NNF spelling; `raw ↔ P` proves for every P of the same truth value (§8 B-26)",
      "25.4"),
    R("copy", "the answer `a ∣ m` is printed (`m=a*b`, or the witness a) (§8 B-12)", "25.11|26.8"),
    R("constant", "the constructor cover is fixed by the structure word of the question", "26.4"),
    R("copy", "phi_end = −(removed cells), the number the question states (§8 B-13)", "26.6"),
    R("constant", "the label is fixed by the extra vectors the template prints (§8 B-24)", "27.3"),
    R("constant", "the kind and the orientation are words of the template (the spot-check S19: 345 of 400 census "
                  "draws; the `orientation-tagged` template, 55 draws, names the kind only and the orientation is "
                  "computed)", "27.7"),
    R("meta", "the answer names which length theorem applies (§10 Q-4)", "27.9"),
    R("constant", "the theorem name in the question (Ceva, Menelaus) fixes the sign", "27.10"),
    # bands 28-29
    R("copy", "the answer is the stated codomain written as a list (§8 B-4; D-86)", "28.3"),
    R("constant", "a kernel-status label over 2 fixed targets (§8 B-13; D-86)", "28.14|28.15"),
    R("constant", "a fixture's status label; the theorem name decides it 1:1, or one fixture (§8 B-1; D-86)",
      r"29\.\d+"),
    # bands 31-37
    R("tool_structure", "47 (size of Ω, size of A) shapes, no fixed-position bind; 3 verdict outcomes", "31.1|31.15"),
    R("not_built", "two shapes, held for a Lean cross-check (§0)", "31.6"),
    R("tool_structure", "the mode needs a frequency count with ties, which no kept call does without a loop (§0); "
                        "the DSL lists every mode", "31.10"),
    R("constant", "the label `rejected:incompatible_dimensions` on every draw, a label the question never states "
                  "(N-35); a 2x3 times 2x2 product", "32.4"),
    # W-VB80 rows of bands 80-84 (2026-11-07; band-80-84-breadth/verified-goal-80-84.md, QUESTIONS-71-84), read on
    # the census draws
    R("unstated", "an unstated order: the eigenvalue pair is largest first on 280/400 draws, smallest first on 64, and "
                  "the question fixes no order (§8 B-5)", "83.9"),
    R("unasked", "an answer label or prefix the question does not write (`unique, ` 282/400, `x=… mod 35`, "
                 "`orbits=`, `max_var=`; Ruling 4 of 2026-11-06) (§8 B-6, B-7, B-9)", r"83\.(1[0136])"),
    R("mismatch", "the question gives data the answer never reads (D-37): `probe=(…)` (83.14), `up to n=…` and "
                  "`sampled at n=…` (84.14); the answer is the stated iz's squared norm or the stated closed form "
                  "at a printed n (§8 B-8, B-10)", r"83\.14|84\.14"),
    R("lean_cannot", "G is never stated, so the orbit-stabilizer statement has no group order to write; the asked "
                     "|orbit|·|stabilizer| is the product m·k of two printed numbers (194 answers) (§8 B-11)", "84.19"),
    R("tool_structure", "the relabeling functor i ↦ x_i makes a name from a number: a program writes it only with "
                        "`str()` (L25) and no Lean type holds the names; the DSL verdict varies (functorial or "
                        "violated, 4 law pairs)", r"82\.1[36]"),
    R("other", "a surface read: the verdict or value is the definition applied to printed data (the pairing "
               "(f(x), g(x)) read off two printed maps, every bit 1, two tags equal, both brackets closed); the DSL "
               "answer follows the data (82.12 9 answers; 84.12 `applies` 213/400; 84.18 `artifact_accepted` "
               "224/400; 81.12 `compact` 203/400)", r"82\.12|84\.1[28]|81\.12"),
    R("reader", "no reading takes the asked structure: a support of 3 or 4 (x,P) pairs, the `∫c·g` request, the "
                "affine map in prose, a centre named by a letter, a union of intervals, a topology `⟨…⟩`, the "
                "vertex range `0..n`", r"80\.1[234]|81\.1[0134-5]"),
    R("unstated", "QUESTIONS-71-84: the old frame asks for no quantity (GENERIC, TERM, LABEL-ONLY: a request verb on "
                  "about a third of the draws, its object frame text); the sibling asks the same family by name",
      r"8[0-3]\.[1-8]|84\.([1-9]|10)"),
    # W-LIBFIRST rows (2026-11-07; DESIGN-GUIDE N-171), read on the census draws
    R("tool_structure", "no library call applies an exponent law to a numeric base and keeps the power (`powsimp`, "
                        "`powdenest`, `simplify` evaluate `3**2*3**6` to 6561); the DSL lanes are sound: the question "
                        "names the rule and the answer `b^k` varies (73-99 answers over 100-109 draws per lane)",
      r"6\.9\.[1-4]", r"power_of_power|product_rule|quotient_rule"),
    # W-G63 rows of bands 63-64 (2026-11-07; family files band-63-64-trig-curved/*.md §8)
    R("copy", "the answer is a given: t already in [0, 2π) on 120/120 (63.2); the tangent plane's coefficients are "
              "P's coordinates and its right side the stated R², 85/85 (64.11) (§8 B-2)",
      r"63\.2|64\.11", r"boundary_wrap|sphere_tangent_plane"),
    R("unstated", "a hidden convention: which angle is polar (64.11, another point on 54/75 draws), affine ax+by=c or "
                  "projective l·[x:y:1]=0 (64.13, 48/48 under the other) (§8 B-9, B-3)",
      r"64\.1[13]", r"sphere_parameter_point|projective_parallel_verdict"),
    R("reader", "no reading takes ∞ written as a point (64.3, 100/100) or the labelled circle `c: (x−…)²+…` "
                "(64.5, 42/66) (§8 B-2)", r"64\.[35]", r"infinity_harmonic|classify_image"),
    R("other", "a surface read: the verdict is one test of a printed value, the definition itself (`Q ≠ −P`, the "
               "sign of Im z, the third coordinate 0, the last row starting 0, 0, `l(P) = 0`, no square or quotient "
               "in f); the DSL verdict follows the data (`false` 46-50%, `true` 51-81%), and a tool record would "
               "compute nothing (§8 B-2)",
      r"64\.(1|3|7|8|12)", r"antipodal_not_unique|upper_half_plane_boundary|parallel_affine|line_incidence|"
                           r"infinity_point|projective_invariant"),
    R("constant", "one answer on every draw of the lane (`0` at t = 0 or a degenerate cone, `undefined` at a pole, "
                  "a center or proportional lines, `false` at [0:0:0], `∞`) (§8 B-1)", r"6[34]\.\d+"),
    # W-VB72 rows of bands 72-75 (2026-11-07; band-72-75-breadth/verified-goal-72-75.md, QUESTIONS-71-84)
    R("mismatch", "MISLEADING: the question says resolve (the resolvent) and the answer is its width", "75.7"),
    R("unasked", "an answer label or prefix the question does not use (`side2=…` 400/400; `reject` 291/400; "
                 "Ruling 4 of 2026-11-06), beside a reader gap on 75.12", r"73\.11|75\.12"),
    R("tool_structure", "every question states a second piece the question says is not asked; lint L31 needs each "
                        "question number in the statement, and no `wording:` line can exempt numbers that vary",
      "72.11"),
    R("reader", "no reading takes the asked structure: a half-open interval, `w=(a+bi)…` expressions, the modulus "
                "relation, a transition table, an NFA, a language description, a gate list, clause lists",
      r"72\.1[34]|73\.(9|1[2356])|75\.(9|1[0134-6])"),
    R("other", "a stale reason: the row says the class is never asked (measured at 3f2124b), but W-DSLB's answer "
               "menu (`Answer continuous, removable or jump.`, `answer_options`) is on 400/400 integrated draws, so "
               "the question fixes the answer form; the lane needs a new coverage decision in the family file",
      r"72\.[28]"),
    R("unstated", "QUESTIONS-71-84: the question asks for no quantity (GENERIC, TERM) or names the target only as a "
                  "data label (LABEL-ONLY); the sibling asks it by name", r"7[235]\.[1-8]|72\.(9|10)"),
    # W-VB76 rows of bands 76-79 (2026-11-07; band-76-79-breadth/verified-goal-breadth.md §8)
    R("tool_structure", "the question writes the term `round_half_up(v, dp)` and asks its value; no kept Python API "
                        "rounds (R-9), and a Lean statement is the arithmetic shadow (§8 B-2)", "77.1"),
    R("copy", "the answer is c₀ + C, two stated numbers; the ODE is not used (400/400, §8 B-4)", "76.10"),
    R("unstated", "two readings disagree: the eigenvalue encoding (76.12, 63/400) or the difference rule drawn and "
                  "not stated (77.13, 195/308) (§8 B-5, B-8)", r"76\.12|77\.13"),
    R("constant", "the template or the class fixes the answer (77.10 the halving count, 78.12, 78.18), or a constant "
                  "field (78.19 H=1) (§8 B-7, B-11)", r"77\.10|78\.1[289]"),
    R("mismatch", "the question gives data the answer never reads (D-37): the bracket, halving and tolerance (77.15), "
                  "u₁ and u₂ (79.9), `[q]`, e and d (79.16) (§8 B-10)", r"77\.15|79\.(9|16)"),
    R("unstated", "the old frame: no request on 0/400 draws and an answer label the question does not ask for; the "
                  "sibling asks the same family by name (§8 B-1)", r"7[6-9]\.[1-9]"),
    # W-API2 Python rows of band 33 (2026-11-07), read on the census draws
    R("unasked", "the question asks a yes/no verdict; the DSL answer appends a witness field it does not ask for "
                 "(`no,k=−4`, `yes,det=−2`, `no,r=[21,7]`, `yes,AP=[[16,0],[16,0]]`, `yes,m=(4,8)`; W-AA39)",
      r"33\.(1|5|6|11)"),
    R("mismatch", "\"the dimension of A\" is not a defined quantity of a 2x2 matrix; the DSL answers the rank "
                  "(`dim=1,eig=−4,0` for A=[[−4,0],[4,0]]) (§8 B-1)", "33.12"),
    R("constant", "one instance on every draw (A = [[1, 3/4], [3/4, 1]])", "33.13"),
    R("unstated", "a unit eigenvector has two answers ±v; the sign rule is not stated", "33.15"),
    R("reader", "the tree and the base case are transcriber residue (§8 B-1)", "34.18"),
    R("unasked", "not built; the census: the decision answer appends `checked=<count>` (true) or a witness `x=` "
                 "(false) by an unstated least rule; the question asks only for the verdict", "34.8"),
    R("not_built", "not built in the H4 pilot; the row claims no defect", r"34\.\d+"),
    R("tool_structure", "the transition table and the word are prose no slot reads, and the run needs iteration",
      "35.12"),
    R("unasked", "not built; the census: 'Is R a partial order on D?' answers `width=` or `fails=<axiom>@<pair>`, "
                 "which the question does not ask", "35.8"),
    R("not_built", "not built in the B35 pilot; the row claims no defect", r"35\.\d+"),
    R("not_built", "the reader reads the data (W-READ); the Lean probe is not done (§8 B-8)", "36.5|36.6"),
    R("unstated", "the question does not define the series (first term, range of k) (§8 B-3)", "36.11"),
    R("unstated", "every 0 < δ ≤ ε/|m| works; the question does not ask for the largest (§8 B-4)", "36.12"),
    R("mismatch", "the question asks to center the values; the answer is `rejected:sigma_zero`", "37.6"),
    R("constant", "a `rejected:<reason>` label on every draw, a label no template states", r"37\.(2|4|7|11)"),
    # bands 38-40
    R("unasked", "not built; the census: a yes/no question (subgroup, homomorphism, normal) answers with appended "
                 "orders `|H|=,n=` / `|dom|=,|cod|=` / `|H|=,|G|=`, as 39.8/40.1/40.4 (maintainer ruling 4)",
      r"38\.(9|13|15)"),
    R("constant", "not built; the census: `orbit=n;stab=1`, the stabilizer constant and the orbit the stated n, as "
                  "40.6", "38.17"),
    R("not_built", "not built in the H4 pilot; the row claims no defect", r"38\.\d+"),
    R("claim_echo", "char(Z_n) = n: the answer is the n of the stated Z_n (claim-echo, see §1)", "39.2"),
    R("constant", "`orbit=n;stab=1`: the stabilizer is constant and the orbit copies n (§6 B-3)", "40.6"),
    R("constant", "the constant `6=1+3+2` (S_3) or `n=n·1`, a copy of the stated order (§6 B-3)", "40.7"),
    # bands 41-52
    R("unstated", "'report fixed points and transposition pairs' answered by two counts: one of two readings (§8 B-1)",
      "41.2"),
    R("unasked", "the question asks only whether the graph exists; the answer adds m or nd (§8 B-2)", "42.2"),
    R("unstated", "the coefficient order is not stated; the other reading changes 306/400 answers (§8 B-3)", "43.1"),
    R("unstated", "the question admits both answers; the least missing value is an unstated rule (§4)", "46.4"),
    R("copy", "the answer copies a stated number on 400/400 draws (§4)", "47.4"),
    R("unstated", "the lexicographically first failing pair, an unstated rule (§4)", "47.6"),
    R("copy", "the answer is the `(p−1)` the question writes (§8 B-2)", "50.3.3"),
    R("unstated", "the period that reduces E (φ(n) or the order of a) is not stated (§8 B-3)", "50.3.4"),
    R("unstated", "the least root, an unstated rule; most draws have two or more roots (§8 B-4)", "50.4|50.5"),
    R("reader", "the sequence is prose; the answer is the ratio of the leading coefficients (§8 B-6)", "52.2"),
    R("copy", "the answer is the two bases the question writes (§8 B-7); a deprecated parent", "52.6"),
    R("unasked", "the answer adds p − 1, which the question does not ask for (§8 B-8)", "52.6.3"),
    R("mismatch", "`inconclusive` is a property of the test; 148/400 terms divide by zero; 12 instances (§8 B-9)",
      "52.6.4"),
    # bands 53-56 (W-RC53 rows, 2026-11-06)
    R("mismatch", "the question asks for the mean and whether it lies in the interval; the answer is the mean alone "
                  "(§8 B-3)", "53.5"),
    R("mismatch", "the verdict is in the answer only when negative, as a label the question does not use; missing "
                  "on 281/400 draws (§8 B-4)", "54.2"),
    R("reader", "an edge set, a string or a word the transcriber reads as no structure (§8 B-5)",
      r"55\.(2|3|5\.4|6)"),
    R("unstated", "whether an item may repeat is not stated; the 0/1 optimum differs on 343/400 draws (§8 B-6)",
      "55.5.3"),
    # bands 58-62 (W-VG58 rows, 2026-11-06). Duplicate rows are held by the measured groups (§6), not by the row.
    R("duplicate_row", "the row: 400/400 questions byte-identical to another stage's, or its instances in other "
                       "words (§8 B-1); a deprecated parent where it says so", r"5[89]\.\d+(\.\d+)?|6[12]\.\d+(\.\d+)?",
      note=r"^duplicate of"),
    R("copy", "the answer is the constant b the question writes, 400/400 draws (§8 B-4)", "60.2.1"),
    R("reader", "`(5x+0) mod 6` is prose the reader leaves as residue (§8 B-3); where the row also says duplicate, "
                "the measured groups hold it (§6)", r"60\.(1|2|2\.3|2\.4|5|6|7)"),
    R("reader", "`x = C_n mod m for c=C_6` is residue that swallows the index of c (§8 B-9)", "62.7"),
    R("mismatch", "no action of a group of the given order has the stated fixed-point counts on 250/400 draws "
                  "(§8 B-8)", "61.4"),
    R("unstated", "which member of the CRT class x is, not stated; the next member gives another answer on "
                  "400/400 (§8 B-13); 62.2 is also a deprecated parent", r"62\.2(\.1|\.4)?"),
    # bands 67-70 (W-OPT67 rows, 2026-11-06)
    R("constant", "one label or value on every draw of the lane (`singular`, `no feasible x`, `no feasible point`, "
                  "`unbounded`, `dual infeasible`, `0`, `negative cycle`, `no path`, `no spanning tree`, "
                  "`no perfect matching`, `no feasible binary vector`, `no exact cover`, `rejected:...`, "
                  "`kappa=1`, `grad=0,CE=0`, `opt=0`, `V=0,a*={}`)", r"6[7-9]\.\d+|70\.\d+", note=r"^constant:"),
    R("copy", "the answer is a number the question writes (a right side, a shift, x₀, h, y, r) or its square "
              "roots: an identity instance (η = 0, λ = 0, γ = 0, η = 1/(2a))", r"6[7-9]\.\d+|70\.\d+",
      note=r"^copy:"),
    R("unstated", "the optimal set is a segment; the question does not say the answer is its vertices", "67.3",
      "tie_edge"),
    R("unstated", "x, y ≥ 0 is not stated, and without it the stated answer is not the optimum or bound",
      r"67\.[45]", "min_lower_bound|min_lp_match"),
    R("unstated", "no primal constraint, or no objective sense, is stated: the answer is not a function of a "
                  "stated problem", r"67\.[46]", "tight_upper_bound|lp_dual_vertex_assembly"),
    R("unasked", "the answer adds a field the question does not ask for (the greedy count, the number of optimal "
                 "assignments, the LP relaxation, the advantage A)", r"68\.[145]|70\.3",
      "coin_counterexample|assignment_tie|lp_relaxation_gap|stage70_policy_improvement.*"),
    R("unstated", "a tie rule, a mask convention or the item order is not stated: other optimal answers exist",
      r"68\.[16]", "interval_schedule|max_cut"),
    R("unstated", "the answer names objects (tasks A, B, C; columns A, B, C) the question does not name",
      r"68\.[14]", "weight_independence|assignment_3x3"),
    R("unstated", "four minimum spanning trees, and the answer names one (also a reader gap)", "68.3",
      "kruskal_tie"),
    R("unstated", "x ∈ {0,1} is not stated; the integer optimum with repeats differs on 86/109 draws", "68.5",
      "binary_knapsack"),
    R("reader", "the transcriber reads no number (`A->B -1`, `AB12`, `A3,C1234`, `AB2,AC5`)",
      r"68\.[2356]", "negative_edge_no_cycle|cycle_property|kruskal_unique|set_cover|tsp_cycle"),
    R("constant", "a fixture: 2 instances and 2 answers on every draw of the lane", "68.4", "perfect_matching"),
    R("unstated", "a fixture of 4 paths; the census: the 4-vertex and 6-vertex paths have several minimum vertex "
                  "covers ({1,3}, {2,3}, {2,4} for edges 12,23,34) and the answer names one", "68.6",
      "vertex_cover_matching_bound"),
    R("unstated", "the question names no quantity, no log base and no variable of the gradient (69.5), or asks "
                  "for neither of the two fields it answers (69.7)", r"69\.[57]",
      "stage69_logistic_ce(_half_prob|_label_zero)?|stage69_ml_assembly.*"),
    R("unstated", "which number of an item is the weight, and whether an item repeats, is not stated; another "
                  "reading changes the answer on 294/400 draws", "70.4",
      "stage70_dp_optimization(_skip_heavy|_tie)?"),
    # bands 65-66: fold rows. The census splits them: two share their form with other answers, four do not.
    R("branch", "a constant-answer lane drawn in a template group whose other lanes answer otherwise (§8 C-2); the "
                "census: all 3 templates of segment_off_line are shared with the other segment lanes", "66.1"),
    R("constant", "the spot-check (S15): 2 of the 3 templates are shared with the quadratic lanes, but template 3 "
                  "says `For the affine function` and pairs with `f''=0, convex` only (14 of 47 census draws of the "
                  "lane; §8 C-3 names it)", "66.2"),
    R("constant", "the family note says fold (§8 B-8), but the census finds the form decides the answer on every "
                  "draw: a singleton domain at the pole, `x≥a,x≤b` with a > b, or `k|x|` with no shift, never "
                  "drawn in a record lane today", r"65\.[16]|66\.[46]"),
    # bands 71, 74
    R("unstated", "the question defines no sequence, and the bound terms contradict the monotone check (§8 B-1; "
                  "D-28)", "71.1"),
    R("unstated", "every draw is 71.4's instance and no question asks for anything (§8 B-6, B-10; D-28)", "71.6"),
    R("unstated", "no template asks for the MST weight (§0; D-42)", "74.5"),
    R("unstated", "QUESTIONS-71-84: the question never names the target (GENERIC), names it only as a data label "
                  "(LABEL-ONLY, REVIEW-1 M-12), or hides a choice (74.3 tie-break, 74.4/74.10 target vertex, "
                  "74.7 min coins or ways, 74.9 witness)", r"74\.\d+"),
]

# Rows whose measurements flag them and whose class stands after a hand check of the census draws:
# (stage regex, lane regex, why). Each was read on real draws (seeds 1-400); the flag stays printed beside it.
ACCEPTED: list = [
    (r"6\.21\.[12]", ".*", "copy: the answer is the stated value with `.00` (`10,000` -> `10,000.00`); the measure "
                             "reads `10000.00` as another numeral"),
    ("10.9", ".*", "copy: `(−r,0), (r,0)` adds the numeral 0, which the question does not print"),
    (r"18\.(7|10|16)|19\.15", ".*", "copy: {0, …, m − 1} restates the one stated m; its numerals are not printed"),
    ("50.3.3", ".*", "copy: the answer is the value of the `(p−1)` the question writes, a numeral it does not print"),
    ("55.2", ".*", "the instance decides: a graph on 6 vertices with 7 or 8 edges is often connected, so 6 vertices "
                   "are reachable on a few wordings; no template word fixes it"),
    ("68.4", "perfect_matching", "a fixture: 2 instances (`edges L1R1,L1R2,L2R2` and `…,L2R1`), each with its one "
                                 "answer; the class names the fixture"),
    ("66.2|14.8", ".*", "constant on a template stratum (66.2: one template of three; 14.8: the degenerate-verdict "
                        "templates); the other templates are shared, so the form measure finds no single answer"),
    ("15.12", ".*", "the template stratum is `# balls into 0 boxes` -> 0: the printed 0 decides, a numeral of the "
                    "instance, not a word of the template"),
    ("15.15", ".*", "the row's tool reason stands; BESIDE it the DSL has a constant stratum (a finding, not held): "
                    "`expected number of fixed points` -> 1 on 62 of 400 draws, the lane 15.2 once removed as a "
                    "constant (strategy.py docstring)"),
    (r"31\.1|35\.(4|12|13)|38\.6", ".*",
     "the instance decides (A ⊄ Ω, a 2-element domain into a 3-element codomain, an absorbing DFA state, a valid "
     "Z_6 table): few instances with the same letters and folded numerals, not a template word"),
    (r"5\.11\.3|23\.10|28\.15|38\.17|40\.[67]|78\.19", ".*",
     "constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a "
     "constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets "
     "(28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer"),
    (r"81\.1[0-5]|82\.1[236]|84\.1[28]", ".*",
     "W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or "
     "disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its "
     "printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X "
     "is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides"),
    (r"72\.[28]", ".*",
     "read 2026-11-07: the printed answer is the menu `Answer continuous, removable or jump.` (W-DSLB); the class "
     "follows from the stated one-sided limits and f(a)"),
    (r"72\.1[34]|73\.13|75\.(9|1[0-6])", ".*",
     "reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or "
     "not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the "
     "fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a "
     "clause's literal structure; the instance decides"),
    (r"14\.[45]|16\.12|23\.4", "zero_from_additivity|zero_solution_degeneracy|n_equals_one",
     "branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the "
     "form is shared with lanes that answer otherwise, so the instance decides"),
    (r"14\.6|34\.6|35\.9|38\.(4|10|11|12|16|18)|18\.2|25\.[24]|68\.5", ".*",
     "a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of "
     "order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet "
     "the answer is computed"),
]


def accepted(stage: str, lane: str) -> str | None:
    for stage_re, lane_re, why in ACCEPTED:
        if re.fullmatch(stage_re, stage) and re.fullmatch(lane_re, lane):
            return why
    return None


def classify(row) -> tuple:
    """(class, why, rule index) of a none row: the first rule that matches. A row no rule matches is an error."""
    for index, rule in enumerate(RULES):
        if rule.matches(row):
            return rule.cls, rule.why, index
    raise LookupError(f"no rule classifies the none row {row.stage} | {row.lane} | {row.tool} | {row.note[:80]}; "
                      "read its draws, add a RULES entry (none_ledger.py docstring, BEFORE A WAVE LANDS, step 3), "
                      f"then run: {REGEN_LEDGER}")


def flags(cls: str, m: dict | None) -> list[str]:
    """Contradictions between a row's class and its census measurements, at fixed anchors only (every draw, one
    answer, no draw). A flag is resolved by changing the rule or by an ACCEPTED entry; it is never ignored."""
    if m is None:
        return ["no draw of this lane in the census"]
    out = []
    lane_constant = m["k"] == 1 and m["n"] >= 2
    if not CLASSES[cls][0] and cls not in ("branch",) and lane_constant and m["wording"] == 1.0:
        out.append("lane-local class, but the lane answers one value and the form decides it on every draw")
    if not CLASSES[cls][0] and cls != "claim_echo" and m["copy"] == 1.0:
        out.append("lane-local class, but the answer is printed in the question on every draw")
    if cls == "branch" and lane_constant and m["wording"] == 1.0:
        out.append("branch, but no draw of the lane shares its form with another answer")
    if cls == "constant" and not lane_constant and m["wording"] < 1.0:
        out.append("constant, but the lane has several answers and the form does not decide them all")
    if not CLASSES[cls][0] and m.get("template", 0.0) > 0.0:
        out.append(f"lane-local class, but a template fixes the answer on {m['template']:.0%} of the lane's draws")
    if cls == "copy" and m["copy"] == 0.0:
        out.append("copy, but the copy measure finds no draw that prints the answer")
    return out


# ---------------------------------------------------------------------------
# The schedule: which stages the SmolLM2 schedules train (old schedule and siblings)
# ---------------------------------------------------------------------------

CONFIGS = ROOT / "configs"
IDEAL = "curriculum/smollm2_staged_ideal.yaml"


def trained_stages() -> tuple[list[str], list[str]]:
    """(old-schedule stages, sibling stages) the ideal schedule trains, in schedule order: the old schedule minus its
    retired stages (`retired_stages`), and the sibling fragments' members."""
    import yaml

    from olympiad_data.curriculum.phase_compose import (
        load_old_schedule, old_schedule_stages, sibling_fragment_members,
    )
    from olympiad_data.curriculum.schedule_compose import real_sample_stages

    from olympiad_data.curriculum.phase_compose import load_retired_stages

    doc = yaml.safe_load((CONFIGS / IDEAL).read_text())
    retired = load_retired_stages(str(doc["retired_stages"]), CONFIGS) if doc.get("retired_stages") else {}
    old = [m for m in real_sample_stages(old_schedule_stages(load_old_schedule(CONFIGS, doc["old_schedule"]), CONFIGS))
           if m not in retired]  # band 85 is retired by ruling (configs/runs/smollm2_retired_stages.yaml)
    siblings = [s for s, _ in sibling_fragment_members(doc["sibling_fragments"], CONFIGS)]
    return old, siblings


# ---------------------------------------------------------------------------
# L5: duplicate stages
# ---------------------------------------------------------------------------

def census_pairs(stages: list[str], census: Path = CENSUS) -> tuple[list[dict], list[dict], dict]:
    """The stage-pair overlaps of the census: (pairs, conflicts, within).

    `pairs` (the duplicate measure), every ordered pair (A, B) whose draws meet at a seed. Per draw of A, counted
    once per B: `same_q` = its question is byte-identical to a question of B at the same seed; `same_a` = and the
    answer is equal; `same_ab` = and the trace body too; `other_words` = no byte-identical question, but B has a
    draw at the same seed with the same numbers, answer and trace body in other words; `covered` = `same_ab` or
    `other_words`. `n_a`, `n_b` are the stages' draw counts.

    `conflicts` (the non-unique target measure), every ordered pair (A, B) where some question A draws, at any
    seed, is a question B draws too (byte-identical `q`, or the same unspun template `t` when it differs from `q`,
    so a difference in spin alone counts as the same question), and B's target for it (answer and trace body) is
    not A's. Per draw of A: `shared` = its question is one B draws; `differ` = and its target is not among B's
    targets for that question; `answer` = and its answer is not among B's answers (else only the trace differs).
    `example` is one such question with both targets.

    `within`, per stage, the draws whose question the same stage also draws with another target (the in-stage
    non-unique target, reported, not held here)."""
    by_seed_q: dict = collections.defaultdict(list)
    by_inst: dict = collections.defaultdict(list)
    by_key: dict = collections.defaultdict(lambda: collections.defaultdict(list))
    size: dict = {}
    for stage in stages:
        draws = [d for d in load_census(stage, census) if "error" not in d]
        size[stage] = len(draws)
        for i, d in enumerate(draws):
            by_seed_q[(d["seed"], d["q"])].append((stage, i, d["a"], d["b"]))
            by_inst[(d["seed"], tuple(NUM.findall(d["q"])), d["a"], d["b"])].append((stage, i, d["q"]))
            keys = {("q", d["q"])} | ({("t", d["t"])} if d["t"] and d["t"] != d["q"] else set())
            for key in keys:
                by_key[key][stage].append((i, d["a"], d["b"], d["seed"]))
    same_q: dict = collections.defaultdict(set)
    same_ab: dict = collections.defaultdict(set)
    same_a: dict = collections.defaultdict(set)
    other: dict = collections.defaultdict(set)
    for hits in by_seed_q.values():
        if len({h[0] for h in hits}) < 2:
            continue
        for sa, ia, aa, ba in hits:
            for sb in {h[0] for h in hits} - {sa}:
                same_q[(sa, sb)].add(ia)
            for sb in {h[0] for h in hits if h[2] == aa} - {sa}:
                same_a[(sa, sb)].add(ia)
            for sb in {h[0] for h in hits if h[2] == aa and h[3] == ba} - {sa}:
                same_ab[(sa, sb)].add(ia)
    for hits in by_inst.values():
        if len({h[0] for h in hits}) < 2:
            continue
        for sa, ia, qa in hits:
            for sb in {h[0] for h in hits if h[2] != qa} - {sa}:
                other[(sa, sb)].add(ia)
    pairs = []
    for key in sorted(set(same_q) | set(other), key=lambda k: (stage_key(k[0]), stage_key(k[1]))):
        a, b = key
        words_only = other[key] - same_q[key]
        pairs.append({"a": a, "b": b, "n_a": size[a], "n_b": size[b], "same_q": len(same_q[key]),
                      "same_a": len(same_a[key]), "same_ab": len(same_ab[key]), "other_words": len(words_only),
                      "covered": len(same_ab[key] | words_only)})

    shared: dict = collections.defaultdict(set)
    differ: dict = collections.defaultdict(set)
    answer: dict = collections.defaultdict(set)
    example: dict = {}
    within: dict = collections.defaultdict(set)
    within_example: dict = {}
    for key in sorted(by_key, key=lambda k: (k[0], k[1])):
        per_stage = by_key[key]
        for stage, hits in per_stage.items():
            if len({(a, b) for _, a, b, _ in hits}) > 1:
                within[stage].update(i for i, _, _, _ in hits)
                within_example.setdefault(stage, {"question": key[1][:EXAMPLE_CHARS], "kind": key[0],
                                                  "answers": sorted({a[:80] for _, a, _, _ in hits})[:3]})
        if len(per_stage) < 2:
            continue
        targets = {st: {(a, b) for _, a, b, _ in hits} for st, hits in per_stage.items()}
        answers = {st: {a for _, a, _, _ in hits} for st, hits in per_stage.items()}
        for sa, hits in per_stage.items():
            for sb in per_stage:
                if sb == sa:
                    continue
                for i, a, b, seed in hits:
                    shared[(sa, sb)].add(i)
                    if (a, b) not in targets[sb]:
                        differ[(sa, sb)].add(i)
                        if a not in answers[sb]:
                            answer[(sa, sb)].add(i)
                        if (sa, sb) not in example:
                            other_a = sorted(answers[sb])[0]
                            example[(sa, sb)] = {"kind": key[0], "question": key[1][:EXAMPLE_CHARS], "seed": seed,
                                                 "answer_a": a[:120], "answer_b": other_a[:120],
                                                 "same_answer": a in answers[sb]}
    conflicts = []
    for key in sorted(differ, key=lambda k: (stage_key(k[0]), stage_key(k[1]))):
        a, b = key
        conflicts.append({"a": a, "b": b, "n_a": size[a], "shared": len(shared[key]), "differ": len(differ[key]),
                          "answer": len(answer[key]), "example": example[key]})
    within_out = {st: {"draws": len(ids), "example": within_example[st]}
                  for st, ids in sorted(within.items(), key=lambda kv: stage_key(kv[0]))}
    return pairs, conflicts, within_out


# Every connected part of the conflict graph, read by hand: (the part's stages, the stages held, unclear, what the
# two DSL texts show). The texts were drawn on the training path and diffed line by line
# (`ignored/spec03/w-none/logs2/conflict_traces.txt`, `conflict_pairchk.txt`). A part with no reading, or a reading
# whose stage set no longer equals its part (a new edge joined it), is unresolved: `ledger` refuses to write.
CONFLICT_READINGS: list = [
    (("2.6", "2.14"), ("2.6",), False,
     "2.6's last line prints a sum of 1,000 or more with no thousands comma (`$= 1549$`) while its own answer and "
     "2.14 print `1,549` (50 of 50 differing draws)"),
    (("4.4.6", "4.11.2"), ("4.11.2",), False,
     "4.11.2's restore line is false: `28 ÷ 14 = 2` and then `$= 20$`, `$dp:1 → 2$` (193 of the 193 division draws "
     "with a restore line, seeds 1-400); it also prints a sign line 4.4.6 does not. Re-read the pair after the fix"),
    (("5.2.1", "5.2.3", "5.3.1"), ("5.3.1",), False,
     "the two-step stage draws a=1 or b=0 and prints degenerate lines (`$1x = 11 − 1$`, `$x = 10 ÷ 1$`, "
     "`$−20 + 0 = −20$`) the one-step stages do not"),
    (("5.2.2", "5.2.4", "5.3.2"), ("5.3.2",), False,
     "as 5.3.1: a=1 or b=0 draws of the two-step stage print `1x` and `+ 0` lines"),
    (("6.3.1", "6.3.2", "6.3.3", "6.3.4", "6.3.5", "6.3.6"), ("6.3.4", "6.3.5"), False,
     "6.3.4 adds a split-middle line (`$x^2 + 9x + x + 9$`) the other five stages do not print; 6.3.5 answers a "
     "perfect square as `(x + 2)^2` where 6.3.2 and 6.3.3 answer `(x + 2)(x + 2)` (the majority form; the fix may "
     "instead move the majority to the square form)"),
    (("6.5.1", "6.5.2", "6.5.3", "6.5.5"), ("6.5.1", "6.5.2", "6.5.3", "6.5.5"), True,
     "each stage solves by its own method (factor, ac split, discriminant, formula) and the question names none, so "
     "there is no majority; 6.5.3 and 6.5.5 also answer unsimplified (`x = (−10 ± √0)/2`). Holding 6.5.1 alone "
     "removes every edge"),
    (("8.7", "8.11"), ("8.7", "8.11"), True,
     "two routes to `not primitive` (gcd of the triple against gcd(m, n) and parity); neither is wrong alone"),
    (("16.8", "16.15"), ("16.8", "16.15"), True,
     "two trace grammars for one sum-of-two-squares question (`route: bounding` against `route: two_squares`)"),
    (("19.14", "28.4"), ("19.14", "28.4"), True,
     "the question names both the proof-state handoff (19.14's goal) and the CRT leaf (28.4's goal); the traces "
     "differ in goal, route, lemma name and check"),
    (("25.8", "25.9"), ("25.8", "25.9"), True,
     "one residue-table contradiction in two spellings (`assemble(contradiction) ⟵ residue_leaves` against "
     "`⊥ ← assemble({L_cases,L_qr})`)"),
    (("25.12", "26.12"), ("25.12", "26.12"), True,
     "the answers differ: 25.12 gives the new root `8`, 26.12 the pair `(30,8)` with its measure; the child pair "
     "order differs too (`(8,30)` against `(30,8)`)"),
    (("38.9", "40.1"), ("38.9",), False,
     "one question (`Is H a subgroup of the ambient group? Values: Z_10, H={0,3}.`): 40.1 answers the verdict only "
     "(`not_subgroup`, W-GFIX39, ruling 4) and 38.9 pads it (`not_subgroup;|H|=2,n=10`); band 38 is outside ruling "
     "4's list"),
    (("38.13", "40.4"), ("38.13",), False,
     "one question (`Is the stated map f a homomorphism? … f:Z_6→Z_3, f=[0,1,2,2,1,0]`): 40.4 answers the verdict only "
     "(`not_homomorphism`, W-GFIX39, ruling 4) and 38.13 still pads it (`not_homomorphism;|dom|=6,|cod|=3`); band "
     "38 is outside ruling 4's list, and 38.13 is held for the padding (`unasked`) as well"),
]


def conflict_parts(conflicts: list[dict], trained: list[str]) -> tuple[list[tuple], dict]:
    """The connected parts of the conflict graph over trained stages (an edge where either stage draws a question
    of the other with another target), each in schedule key order, and the edge sets."""
    trained_set = set(trained)
    edges: dict = collections.defaultdict(set)
    for c in conflicts:
        if c["differ"] and c["a"] in trained_set and c["b"] in trained_set:
            edges[c["a"]].add(c["b"])
            edges[c["b"]].add(c["a"])
    parts, seen = [], set()
    for start in sorted(edges, key=stage_key):
        if start in seen:
            continue
        part, todo = set(), [start]
        while todo:
            x = todo.pop()
            if x not in part:
                part.add(x)
                todo += [y for y in edges[x] if y not in part]
        seen |= part
        parts.append(tuple(sorted(part, key=stage_key)))
    return parts, edges


def conflict_proposal(part: tuple, edges: dict) -> tuple[list[str], bool]:
    """The degree heuristic, offered for a part nobody has read yet: the member with the most edges is the odd one
    out when it stands alone at the top (6.3.4 against 6.3.1-6.3.6); it is removed and the step repeats. When
    members tie at the top they are all proposed and the proposal is unclear."""
    left = {x: set(edges[x]) & set(part) for x in part}
    out, unclear = [], False
    while any(left.values()):
        top = max(len(v) for v in left.values())
        leaders = sorted((x for x in left if len(left[x]) == top), key=stage_key)
        unclear |= len(leaders) > 1
        for x in leaders:
            out.append(x)
            for y in left.pop(x):
                if y in left:
                    left[y].discard(x)
    return sorted(out, key=stage_key), unclear


def conflict_holds(conflicts: list[dict], trained: list[str],
                   readings: list | None = None) -> tuple[dict, list[str]]:
    """The stages held for a cross-stage conflict, and the parts no reading resolves.

    Returns ({stage: {"with": [...], "unclear": bool, "why": str}}, [unresolved part messages])."""
    readings = CONFLICT_READINGS if readings is None else readings
    by_part = {frozenset(r[0]): r for r in readings}
    parts, edges = conflict_parts(conflicts, trained)
    held: dict = {}
    unresolved = []
    for part in parts:
        reading = by_part.get(frozenset(part))
        if reading is None:
            proposal, unclear = conflict_proposal(part, edges)
            unresolved.append(f"conflict part {', '.join(part)}: no CONFLICT_READINGS entry (read both DSL texts; "
                              f"the degree heuristic proposes {', '.join(proposal)}"
                              + (", unclear)" if unclear else ")"))
            continue
        _, hold, unclear, why = reading
        for x in hold:
            held[x] = {"with": sorted(edges[x], key=stage_key), "unclear": unclear, "why": why}
    return held, unresolved


def duplicate_groups(pairs: list[dict], order: list[str]) -> tuple[list[dict], dict]:
    """Groups of stages that add no draw over another member, and the stages to hold out.

    A stage A is covered by B when every draw of A is a draw of B at the same seed with the same answer and trace
    body: byte-identical or in other words (`covered == n_a`). Mutually
    covered stages form a group (union of the cover relation both ways); every member but the first in `order`
    is held as 'duplicate of <first>'. A stage covered one way only (a subset) is held as 'duplicate of <B>'
    when it comes after B in `order`. Stages outside `order` (not trained) are never held."""
    pos = {s: i for i, s in enumerate(order)}
    covers = {(p["a"], p["b"]): p for p in pairs if p["n_a"] and p["covered"] == p["n_a"]}
    parent: dict = {}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x

    for a, b in covers:
        if (b, a) in covers:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb, key=stage_key)] = min(ra, rb, key=stage_key)
    members: dict = collections.defaultdict(set)
    for a, b in covers:
        if (b, a) in covers:
            members[find(a)].update({a, b})
    groups, held = [], {}
    for root in sorted(members, key=stage_key):
        group = sorted(members[root], key=lambda s: (pos.get(s, 10**9), stage_key(s)))
        keep = group[0]
        kinds = sorted({"byte-identical" if covers[(m, keep)]["same_ab"] == covers[(m, keep)]["n_a"] else
                        "other words" for m in group[1:] if (m, keep) in covers})
        groups.append({"members": group, "keep": keep, "kind": ", ".join(kinds) or "byte-identical",
                       "pairs": [covers[(m, keep)] for m in group[1:] if (m, keep) in covers]})
        for m in group[1:]:
            if m in pos and keep in pos:
                held[m] = keep
    for (a, b), p in sorted(covers.items(), key=lambda kv: (stage_key(kv[0][0]), stage_key(kv[0][1]))):
        if (b, a) in covers or a in held or a not in pos or b not in pos or pos[a] < pos[b]:
            continue
        groups.append({"members": [b, a], "keep": b, "kind": "subset", "pairs": [p]})
        held[a] = b
    return groups, held


# ---------------------------------------------------------------------------
# The ledger
# ---------------------------------------------------------------------------

LEDGER_MD = ROOT / "docs/specs/03-tool-program-compiler/none-ledger.md"
LEDGER_TSV = ROOT / "docs/specs/03-tool-program-compiler/none-ledger.tsv"
HOLDOUT = CONFIGS / "runs/smollm2_dsl_holdout.yaml"

# The regeneration commands a wave runs before it lands (module docstring, "BEFORE A WAVE LANDS"); the staleness
# test and `check` print them.
REGEN_LEDGER = "./.venv/bin/python scripts/trace_design/none_ledger.py ledger"
REGEN_CENSUS = ("flock /tmp/olympiad-phaseB-local-3.lock env OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= "
                "./.venv/bin/python scripts/trace_design/none_ledger.py census --workers 2 && " + REGEN_LEDGER)
CONFLICT = "conflict"  # the holdout class: 'conflict with <stages>'
TSV_COLUMNS = ("stage", "lane", "tool", "class", "breaks", "why", "d_ids", "sec8", "family", "draws", "lane_share",
               "answers", "modal_share", "copy_share", "form_decides", "instances", "flags", "example_seed",
               "example_question", "example_answer", "note")


def _cell(value) -> str:
    return re.sub(r"[\t\r\n]+", " ", str(value))


def instance_floor() -> int:
    from olympiad_data.tool_records.instances import INSTANCE_FLOOR

    return INSTANCE_FLOOR


# Hand readings (2026-11-07): rows whose rule class `constant` names a constant part of the DSL answer itself, which
# the lane measures (one answer, a template) cannot see because another part varies. These rows stay `constant`.
DSL_CONSTANT_READINGS: list = [
    (r"38\.17|40\.6", ".*", "`orbit=n;stab=1` on 400/400 draws: the stabilizer is constant and the orbit is the "
                            "stated n (9 answers over 400 draws)"),
    ("40.7", ".*", "`6=1+3+2` (the S_3 class equation) on 152/400 draws, else `n=n·1`, a copy of the stated order "
                   "(11 answers over 400 draws)"),
    ("23.10", "obstruct", "every m = 4 draw answers 3 (56/109): a constant on the m = 4 stratum of the DSL answer"),
]


def dsl_constant_reading(stage: str, lane: str) -> str | None:
    for stage_re, lane_re, why in DSL_CONSTANT_READINGS:
        if re.fullmatch(stage_re, stage) and re.fullmatch(lane_re, lane):
            return why
    return None


def dsl_confirms_constant(m: dict) -> bool:
    """A `constant` none row breaks the DSL contract only when the DSL lane confirms it: its DSL answer is one value
    AND the question decides it, either by its words (a template fixes the answer on some draw: `template` > 0) or
    by its data (one instance). A lane whose one answer is a verdict the varying data decides (32.4's
    `rejected:incompatible_dimensions` for a 2x3 times 2x2 product) is sound DSL; the none reason is about the tool
    record's label (Q-DSL W8). A lane that any DSL measure flags as breaking (`flags` of a lane-local class: the
    form decides the one answer stage-wide, the answer is printed on every draw, a template fixes some draws)
    confirms it too: the row stays `constant`."""
    if m["k"] == 1 and (m["template"] > 0.0 or m["instances"] == 1):
        return True
    return bool(flags("tool_label", m))


# ---------------------------------------------------------------------------
# Measured DSL triggers (Q-DSL audit, orchestrator 2026-11-06): the census itself finds a defect of the trained
# DSL corpus, with no none row needed. A trigger that fires on a trained stage needs a hand reading
# (TRIGGER_READINGS: hold or not, and why); a stage is released as soon as its trigger stops firing.
# ---------------------------------------------------------------------------

TRIGGERS: dict = {
    "false_equality": "a trace line states a numeric equality whose sides differ in exact arithmetic (the Q-DSL "
                      "`inline_check.py` measure, `false_equalities`)",
    "wrong_answer": "an independent oracle (`ANSWER_ORACLES`) gives another answer set than the DSL answer",
    "internal_conflict": "the stage draws one question (byte-identical, or one unspun template) with two targets "
                         "at two seeds",
    "constant_data": "fewer DSL instances over seeds 1-400 than the instance floor (maintainer ruling 1, D-83; W-D83's "
                     "instance: the trace with one-letter names canonical, plus the answer), or a computed trace "
                     "line (`computed_line`) that every draw prints alike",
    "dsl_copy": "the DSL answer occurs verbatim in the question (`verbatim_copy`) on half the draws or more "
                "(`LEAK_HI` = 0.50 of `scripts/audit_trace_quality.py`)",
    "cert_fail": "every census certification attempt fails (seeds 1-40 of every generator): a shard cannot "
                 "produce a sample and the run stops",
}
LEAK_HI = 0.50
CENSUS_DERIVED = (DUPLICATE, CONFLICT, *TRIGGERS)  # holdout classes the census finds, not a none row


def fired_triggers(stage: str, data: dict) -> list[tuple[str, dict]]:
    """The triggers that fire on `stage`, each with its evidence ({share, text})."""
    st = data["lanes"][stage]["_stage"]
    n = max(1, st["draws"])
    out = []
    if st.get("fe_n"):
        ex = st["fe_ex"]
        out.append(("false_equality", {"share": st["fe_n"] / n, "text": f"{st['fe_n']}/{st['draws']} draws, "
                    f"{st['fe_lines']} distinct lines; seed {ex['seed']}: `{ex['line'][:120]}` ({ex['a']} ≠ "
                    f"{ex['b']})"}))
    if st.get("or_bad_n"):
        ex = st["or_ex"]
        out.append(("wrong_answer", {"share": st["or_bad_n"] / n, "text": f"{st['or_bad_n']}/{st['or_n']} parsed "
                    f"draws; seed {ex['seed']}: `{ex['q'][:110]}` -> `{ex['a']}`, all solutions {ex['truth']}"}))
    w = data["within"].get(stage)
    if w:
        out.append(("internal_conflict", {"share": w["draws"] / n, "text": f"{w['draws']}/{st['draws']} draws; "
                    f"`{w['example']['question'][:110]}` -> {' / '.join(w['example']['answers'])}"}))
    from olympiad_data.tool_records.instances import INSTANCE_FLOOR

    if st["dsl_inst"] < INSTANCE_FLOOR or st["const_calc"]:
        calc = f"; computed alike in every draw: {', '.join('`' + c[:70] + '`' for c in st['const_calc'])}" \
            if st["const_calc"] else ""
        out.append(("constant_data", {"share": 1.0, "text": f"{st['dsl_inst']} DSL instance(s) over seeds 1-400 "
                    f"(floor {INSTANCE_FLOOR}){calc}"}))
    if st["vcopy_n"] / n >= LEAK_HI:
        out.append(("dsl_copy", {"share": st["vcopy_n"] / n, "text": f"{st['vcopy_n']}/{st['draws']} draws print "
                    f"the answer verbatim"}))
    if st["cert_n"] and st["cert_fail_n"] == st["cert_n"]:
        out.append(("cert_fail", {"share": 1.0, "text": f"{st['cert_fail_n']}/{st['cert_n']} certifications fail: "
                    f"{st.get('cert_ex', '')[:150]}"}))
    return out


# Hand readings of fired triggers: (trigger, stage regex, hold, why). Every trigger that fires on a trained stage
# must match exactly one reading, or `ledger` refuses; a reading no fired trigger uses fails the test (the trigger
# stopped firing: delete the reading). `hold=False` records a reading that the measure fires on sound DSL (a verdict
# menu, a complete small space, a notation the renderer fix owns) and says why.
# Readings released by fixes so far (deleted when their trigger stopped firing, ledger §6): round 3's false
# equalities (W-DSLA: bands 2-4, 3.13.x, 5.9.3, 6.21.2, 6.22.2, 7.6, 31.15, 38.13/40.4, the parentheses and Newton
# lines), 6.16.2's wrong answer (W-DSLA), the in-stage conflicts of 3.2, 8.1, 12.x, 14.x, 17.x, 22.x, 23.x, 26.x,
# 66.4, 77.2 and 78.8 (W-DSLB), 26.2-26.4's certification failure (W-DSLB), the CRT leaves of 28.7-30.12 (W-DSLB),
# 24.7's copy (W-DSLB).
TRIGGER_READINGS: list = [
    # false_equality (hand-read 2026-11-06, one flagged draw per stage)
    ("false_equality", r"34\.1", False,
     "`(Q^P)=0^0=0` is Boolean: `^` is ∧ in band 34, and 0 ∧ 0 = 0; the measure reads `^` as a power"),
    # internal_conflict: every one is a choice the question does not fix; a collision is rare when questions are
    # diverse, but the choice is drawn on every draw, so the share is not the defect rate
    ("internal_conflict", r"6\.17\.[12]|10\.7|11\.4|16\.4", True,
     "the trace carries data the question does not state: the parent function (|x| or x²), the two lines, the "
     "power value, the vertex method"),
    ("internal_conflict", r"20\.\d+", True,
     "a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question"),
    # constant_data
    ("constant_data", r"18\.(7|10|16)|19\.15|20\.7|21\.15|25\.1|26\.4|28\.(9|14|15)|29\.\d+|30\.5|38\.14|39\.15|40\.3",
     True, "fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer "
           "pairs, not the math"),
    ("constant_data", r"19\.16", True,
     "one CRT pair in every draw (`x≡2 mod 6, x≡8 mod 9` → `x≡8 mod 18`): a constant leaf no varying line uses"),
    ("constant_data", r"78\.(9|19)", True,
     "p=(1/2,1/2) in every draw: the entropy and cross-entropy lines and the answer's `H=1` are constant"),
    ("constant_data", r"26\.20|55\.1|83\.(7|15)", False,
     "the constant line is fixed by the math or by the stated design, and the varying computation uses it: the "
     "last move `2=2·1 → 2−1=1` of every orbit to 1, the base case T(1)=1, the sums of the stated grid t=0..3"),
    # dsl_copy (whole-token copy, menus excluded)
    ("dsl_copy", r"24\.21", True,
     "the answer is the claim (`k^6 ≥ 0`) and the one line between (`6=2·3 → k^6=(k^3)²`) holds no value the "
     "question does not give by substitution (the goal==answer rule of the root CLAUDE.md, as 24.7 was)"),
    ("dsl_copy", r"30\.10", True,
     "the generator draws dist(O,l)=R/2 on 215/400 draws, where R²/(2d)=R: the answer copies the stated R"),
    ("dsl_copy", r"24\.(6|14)", False,
     "a proof target is the claim, and the lines between hold derived values (the residue case factors `n==1 mod 2 "
     "-> 2 | n+3`): the goal==answer rule passes, as for 24.6"),
    ("dsl_copy", r"21\.(7|14)", False,
     "the theorem is an equality (central angle = arg(b/a)) or the reduction mod 180° is the identity on half the "
     "draws: claim-echo, the 9.2 class the repair-queue rulings keep"),
    ("dsl_copy", r"32\.14|54\.2\.4|39\.(8|12|14)|40\.(1|4|8|11)", False,
     "a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, "
     "`Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible`, `claim=field`); "
     "the verdict needs the determinant, the eigenspace, closure, a root search, primality; the other answer is "
     "`not_<word>` on 46-49% of draws (W-GFIX39 made these answers the verdict only, ruling 4)"),
]

# Repair-queue ids for a fired trigger, linked in the holdout entry.
TRIGGER_D_IDS: dict = {}  # (trigger, stage) -> D-ids; 6.16.2 (D-56) was the only one, released by W-DSLA


def trigger_holds(data: dict, trained: list[str], readings: list | None = None) -> tuple[dict, dict, list[str]]:
    """({stage: [(trigger, evidence)]} fired on trained stages, {stage: [(trigger, evidence)]} held, unresolved)."""
    readings = TRIGGER_READINGS if readings is None else readings
    fired: dict = {}
    held: dict = {}
    unresolved = []
    for stage in trained:
        if stage not in data["lanes"]:
            continue
        for trigger, evidence in fired_triggers(stage, data):
            fired.setdefault(stage, []).append((trigger, evidence))
            matches = [r for r in readings if r[0] == trigger and re.fullmatch(r[1], stage)]
            if len(matches) != 1:
                unresolved.append(f"trigger {trigger} on {stage} ({evidence['text'][:140]}): "
                                  f"{len(matches)} TRIGGER_READINGS entries match, need exactly 1")
                continue
            evidence = dict(evidence, why=matches[0][3], hold=matches[0][2])
            fired[stage][-1] = (trigger, evidence)
            if matches[0][2]:
                held.setdefault(stage, []).append((trigger, evidence))
    return fired, held, unresolved


def build_ledger(data: dict | None = None) -> dict:
    """Every none row with its class, links and measurements; the per-stage contract-break list; the duplicate
    groups; the cross-stage conflicts; the DSL holdout. Reads the family files, the queue notes, the schedule and
    the committed census measurements (`data`, default CENSUS_JSON); draws nothing."""
    data = load_census_json() if data is None else data
    entries = queue_entries()
    old, siblings = trained_stages()
    trained = [*old, *siblings]
    trained_set = set(trained)
    measures: dict = {}
    rows = []
    for row in none_rows():
        cls, why, _ = classify(row)
        if row.stage not in measures:
            measures[row.stage] = stage_measures(row.stage, data)
        m = measures[row.stage].get(row.lane)
        rule_class = cls
        if cls == "constant" and m is not None and not dsl_confirms_constant(m) \
                and not dsl_constant_reading(row.stage, row.lane) \
                and data["lanes"][row.stage]["_stage"]["dsl_inst"] >= instance_floor():
            cls = "tool_label"
            why = (f"rule class constant ({why}); the DSL lane is a verdict the data decides: "
                   f"{m['instances']} instances, no template fixes the answer")
        found = flags(cls, m)
        accepted_why = accepted(row.stage, row.lane) if found else None
        rows.append({
            "stage": row.stage, "lane": row.lane, "tool": row.tool, "class": cls, "rule_class": rule_class,
            "breaks": "yes" if CLASSES[cls][0] else "no", "why": why,
            "d_ids": " ".join(queue_links(row.stage, row.note, entries)),
            "sec8": " ".join(rid for rid, _ in cited_section8(row)),
            "family": str(Path(row.path).relative_to(ROOT)),
            "draws": m["n"] if m else 0, "lane_share": f"{m['share']:.3f}" if m else "",
            "answers": m["k"] if m else "", "modal_share": f"{m['top_share']:.3f}" if m else "",
            "copy_share": f"{m['copy']:.3f}" if m else "", "form_decides": f"{m['wording']:.3f}" if m else "",
            "instances": m["instances"] if m else "",
            "flags": "; ".join(f"ACCEPTED ({accepted_why}): {f}" if accepted_why else f for f in found),
            "unresolved": bool(found) and not accepted_why,
            "example_seed": m["example"]["seed"] if m else "", "example_question": m["example"]["q"] if m else "",
            "example_answer": m["example"]["a"] if m else "", "note": row.note,
        })
    pairs = [p for p in data["pairs"] if p["a"] in trained_set and p["b"] in trained_set]
    groups, dup_held = duplicate_groups(pairs, trained)
    conflicts = [c for c in data["conflicts"] if c["a"] in trained_set and c["b"] in trained_set]
    conflict_held, conflict_unresolved = conflict_holds(conflicts, trained)
    holdout: dict = {}
    for r in rows:
        if r["breaks"] == "yes":
            entry = holdout.setdefault(r["stage"], {"class": set(), "lanes": [], "d_ids": set(), "share": 0.0})
            entry["class"].add(r["class"])
            entry["lanes"].append(f"{r['lane']} ({r['tool']})")
            entry["d_ids"].update(r["d_ids"].split())
    for stage, entry in holdout.items():
        breaking = {r["lane"] for r in rows if r["stage"] == stage and r["breaks"] == "yes"}
        # count draws, not float shares: a sum over a set order would round differently between runs
        draws = sum(measures[stage][lane]["n"] for lane in sorted(breaking) if lane in measures[stage])
        entry["share"] = draws / max(1, measures[stage]["_stage"]["draws"])
    for stage, keep in dup_held.items():
        entry = holdout.setdefault(stage, {"class": set(), "lanes": [], "d_ids": set(), "share": 1.0})
        entry["class"].add(f"{DUPLICATE} of {keep}")
        entry["share"] = 1.0
        entry["d_ids"].update(e["id"] for e in entries if stage in e["stages"] and "duplicate" in e["title"].lower())
    for stage, c in conflict_held.items():
        entry = holdout.setdefault(stage, {"class": set(), "lanes": [], "d_ids": set(), "share": 0.0})
        entry["class"].add(f"{CONFLICT} with {', '.join(c['with'])}" + (" (unclear which is wrong)"
                                                                        if c["unclear"] else ""))
        n_a = max((x["n_a"] for x in conflicts if x["a"] == stage), default=1)
        differ = max((x["differ"] for x in conflicts if x["a"] == stage), default=0)
        entry["share"] = max(entry["share"], differ / max(1, n_a))
    fired, trigger_held, trigger_unresolved = trigger_holds(data, trained)
    for stage, items in trigger_held.items():
        entry = holdout.setdefault(stage, {"class": set(), "lanes": [], "d_ids": set(), "share": 0.0})
        for trigger, evidence in items:
            entry["class"].add(trigger)
            entry["share"] = max(entry["share"], evidence["share"])
        entry["d_ids"].update(d for trigger, _ in items for d in TRIGGER_D_IDS.get((trigger, stage), ()))
    held = {s: entry for s, entry in holdout.items() if s in trained_set}
    return {"rows": rows, "pairs": pairs, "groups": groups, "conflicts": conflicts, "conflict_held": conflict_held,
            "conflict_unresolved": conflict_unresolved + trigger_unresolved, "fired": fired,
            "trigger_held": trigger_held,
            "within": {s: w for s, w in data["within"].items() if s in trained_set},
            "holdout": holdout, "held": held, "old": old, "siblings": siblings, "measures": measures,
            "inputs": data["inputs"]}


def holdout_yaml(ledger: dict) -> str:
    """The DSL holdout fragment both SmolLM2 schedules read (`phase_compose.load_dsl_holdout`)."""
    lines = [
        "# DSL holdout: trained stages whose DSL rows no phase samples until their generator is fixed.",
        "# GENERATED by scripts/trace_design/none_ledger.py (`ledger`); do not hand-edit. `check` and",
        "# tests/curriculum/test_none_ledger.py fail when it is stale.",
        "# maintainer ruling 2026-11-06 (the none plan): a stage whose none reason breaks the pretraining contract,",
        "# every duplicate stage but one, and the odd stage of a cross-stage conflict are held out of every phase",
        "# that samples DSL rows (Phase A, the Phase B replay and sibling stages, Phase C).",
        f"# Census inputs: {ledger['inputs']}",
        "# Ledger: docs/specs/03-tool-program-compiler/none-ledger.md; rows: none-ledger.tsv.",
        "stages:",
    ]
    for stage in sorted(ledger["held"], key=stage_key):
        e = ledger["held"][stage]
        classes = sorted(e["class"])
        lines.append(f'  "{stage}":')
        lines.append(f"    class: [{', '.join(json.dumps(c) for c in classes)}]")
        lines.append(f"    d_ids: [{', '.join(sorted(e['d_ids'], key=lambda d: int(d[2:])))}]")
        lanes = ", ".join(e["lanes"]) if e["lanes"] else "every lane"
        lines.append(f"    lanes: {json.dumps(lanes, ensure_ascii=False)}")
    return "\n".join(lines) + "\n"


def ledger_tsv(ledger: dict) -> str:
    out = ["\t".join(TSV_COLUMNS)]
    for r in ledger["rows"]:
        out.append("\t".join(_cell(r[c]) for c in TSV_COLUMNS))
    return "\n".join(out) + "\n"


def _md_table(header: list, rows: list) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(_cell(c).replace("|", "\\|") for c in row) + " |" for row in rows]
    return out


def ledger_sections(ledger: dict) -> dict:
    """The generated sections of none-ledger.md, by marker name."""
    rows = ledger["rows"]
    old = set(ledger["old"])
    sec: dict = {}
    by_class = collections.Counter(r["class"] for r in rows)
    stages_by_class: dict = collections.defaultdict(set)
    for r in rows:
        stages_by_class[r["class"]].add(r["stage"])
    sec["counts"] = _md_table(
        ["class", "breaks the contract", "rows", "stages"],
        [[c, "yes" if CLASSES[c][0] else "no", by_class[c], len(stages_by_class[c])]
         for c in CLASSES if by_class[c]]
        + [["**all**", "", len(rows), len({r["stage"] for r in rows})]])
    breaking = sorted({r["stage"] for r in rows if r["breaks"] == "yes"}, key=stage_key)
    local = sorted({r["stage"] for r in rows} - set(breaking), key=stage_key)
    trained = old | set(ledger["siblings"])
    stage_rows = []
    for stage in breaking:
        e = ledger["holdout"][stage]
        classes = sorted(c for c in e["class"] if not c.startswith(CENSUS_DERIVED))
        stage_rows.append([stage, ", ".join(classes), "; ".join(e["lanes"]),
                           " ".join(sorted(e["d_ids"], key=lambda d: int(d[2:]))), f"{e['share']:.2f}",
                           "yes" if stage in trained else "no (no schedule trains it)"])
    sec["breaks"] = _md_table(["stage", "classes", "breaking lanes (tool)", "D-ids", "share of the stage's draws",
                               "trained (held)"], stage_rows)
    break_rows = [r for r in rows if r["breaks"] == "yes"]
    local_all = {r["stage"] for r in rows if r["breaks"] == "no"}
    held = ledger["held"]
    n_dup = sum(1 for e in held.values() if any(c.startswith(DUPLICATE) for c in e["class"]))
    n_dup_only = sum(1 for e in held.values() if all(c.startswith(DUPLICATE) for c in e["class"]))
    n_con = sum(1 for e in held.values() if any(c.startswith(CONFLICT) for c in e["class"]))
    n_con_only = sum(1 for e in held.values() if all(c.startswith(CONFLICT) for c in e["class"]))
    held_old = [s for s in ledger["old"] if s in held]
    held_sib = [s for s in ledger["siblings"] if s in held]
    sec["summary"] = [
        f"- None rows: {len(rows)} over {len({r['stage'] for r in rows})} stages.",
        f"- Contract breaks: {len(break_rows)} rows over {len(breaking)} stages "
        f"({sum(1 for s in breaking if s in old)} of them old-schedule stages).",
        f"- Lane-local reasons: {len(rows) - len(break_rows)} rows over {len(local_all)} stages; {len(local)} of "
        f"those stages have no breaking row, and {sum(1 for s in local if s in old and s not in held)} of these "
        f"are old-schedule stages that train (not held).",
        f"- Duplicates: {len(ledger['groups'])} groups and covers; {n_dup} held stages are duplicates "
        f"({n_dup_only} for that reason only).",
        f"- Conflicts: {len({tuple(sorted((c['a'], c['b']), key=stage_key)) for c in ledger['conflicts']})} "
        f"trained stage pairs draw one question with two targets; {n_con} held stages are in a conflict "
        f"({n_con_only} for that reason only).",
        f"- Held out of every DSL phase: {len(held)} trained stages ({len(held_old)} old-schedule, "
        f"{len(held_sib)} siblings). Old stages trained as DSL {len(ledger['old'])} -> "
        f"{len(ledger['old']) - len(held_old)}; siblings {len(ledger['siblings'])} -> "
        f"{len(ledger['siblings']) - len(held_sib)}.",
        f"- Measured DSL triggers: {sum(len(v) for v in ledger['fired'].values())} fire on "
        f"{len(ledger['fired'])} trained stages; {len(ledger['trigger_held'])} stages held for one "
        f"({sum(1 for s, e in held.items() if e['class'] <= set(TRIGGERS))} for that reason only).",
        f"- Constant rows the DSL lane does not confirm (`tool_label`, not held): "
        f"{sum(1 for r in rows if r['class'] == 'tool_label')} rows over "
        f"{len({r['stage'] for r in rows if r['class'] == 'tool_label'})} stages.",
        f"- Census inputs digest: `{ledger['inputs'][:16]}` (the staleness test recomputes it).",
    ]
    trig_rows = []
    for stage in sorted(ledger["fired"], key=stage_key):
        for trigger, ev in ledger["fired"][stage]:
            trig_rows.append([stage, trigger, "yes" if ev.get("hold") else "no", ev["text"][:200],
                              ev.get("why", "UNREAD")[:200]])
    sec["triggers"] = _md_table(["stage", "trigger", "held", "evidence (seeds 1-400)", "reading"], trig_rows) \
        if trig_rows else ["No trigger fires on a trained stage."]
    local_rows = []
    for stage in local:
        classes = sorted({r["class"] for r in rows if r["stage"] == stage})
        local_rows.append([stage, ", ".join(classes),
                           ", ".join(f"{r['lane']} ({r['tool']})" for r in rows if r["stage"] == stage)])
    sec["local"] = _md_table(["stage", "classes", "lanes (tool)"], local_rows)
    group_rows = []
    for g in ledger["groups"]:
        counts = "; ".join(f"{p['a']}~{p['b']}: same q {p['same_q']}/{p['n_a']}, same q+answer+trace "
                           f"{p['same_ab']}/{p['n_a']}, other words {p['other_words']}/{p['n_a']}" for p in g["pairs"])
        mark = f"{DUPLICATE} of {g['keep']}"
        held_here = [m for m in g["members"] if mark in ledger["holdout"].get(m, {}).get("class", set())]
        group_rows.append([" = ".join(g["members"]), g["kind"], g["keep"], ", ".join(held_here) or "none", counts])
    sec["duplicates"] = _md_table(["group", "kind", "kept", "held", "counts (seeds 1-400)"], group_rows)
    partial = [p for p in ledger["pairs"] if key_lt(p["a"], p["b"]) and
               not any({p["a"], p["b"]} <= set(g["members"]) for g in ledger["groups"])]
    sec["partial"] = _md_table(
        ["A", "B", "draws A, B", "same question, same seed", "same q, answer and trace", "same instance, other words"],
        [[p["a"], p["b"], f"{p['n_a']}, {p['n_b']}", p["same_q"], p["same_ab"], p["other_words"]] for p in partial])
    con_rows = []
    by_pair = {(c["a"], c["b"]): c for c in ledger["conflicts"]}
    for (a, b) in sorted({tuple(sorted((c["a"], c["b"]), key=stage_key)) for c in ledger["conflicts"]},
                         key=lambda k: (stage_key(k[0]), stage_key(k[1]))):
        ab, ba = by_pair.get((a, b)), by_pair.get((b, a))
        ex = (ab or ba)["example"]
        held_here = [s for s in (a, b) if s in ledger["conflict_held"]]
        con_rows.append([a, b,
                         f"{ab['differ']}/{ab['n_a']} ({ab['answer']} another answer)" if ab else "0",
                         f"{ba['differ']}/{ba['n_a']} ({ba['answer']} another answer)" if ba else "0",
                         ", ".join(held_here) or "none",
                         f"{'spin only' if ex['kind'] == 't' else 'byte-identical'}, seed {ex['seed']}: "
                         f"{ex['question'][:120]} -> {ex['answer_a'][:40]} / {ex['answer_b'][:40]}"
                         + (" (same answer, another trace)" if ex["same_answer"] else "")])
    sec["conflicts"] = _md_table(
        ["A", "B", "A's draws with another target in B", "B's draws with another target in A", "held", "example"],
        con_rows) if con_rows else ["No two trained stages draw one question with two targets."]
    parts, _ = conflict_parts(ledger["conflicts"], [*ledger["old"], *ledger["siblings"]])
    readings = {frozenset(r[0]): r for r in CONFLICT_READINGS}
    if parts:
        sec["conflicts"] += ["", "Each connected part, read by hand (`CONFLICT_READINGS`):", ""] + _md_table(
            ["part", "held", "which is wrong", "what the two DSL texts show"],
            [[", ".join(part), ", ".join(readings[frozenset(part)][1]),
              "unclear: all held" if readings[frozenset(part)][2] else "clear", readings[frozenset(part)][3]]
             for part in parts if frozenset(part) in readings])
    within = ledger["within"]
    sec["within"] = _md_table(
        ["stage", "draws", "example question", "its answers"],
        [[s, w["draws"], w["example"]["question"][:120], " / ".join(w["example"]["answers"])]
         for s, w in within.items()]) if within else ["No trained stage draws one question with two targets."]
    cls_band: dict = collections.defaultdict(collections.Counter)
    for stage, e in held.items():
        key = "+".join(sorted(c for c in e["class"] if not c.startswith(CENSUS_DERIVED))
                       + [d for d in CENSUS_DERIVED if any(c.startswith(d) for c in e["class"])])
        cls_band[key][stage.split(".")[0]] += 1
    sec["holdout"] = _md_table(
        ["classes", "stages", "by band"],
        [[k, sum(v.values()), ", ".join(f"{b}: {n}" for b, n in sorted(v.items(), key=lambda kv: int(kv[0])))]
         for k, v in sorted(cls_band.items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))]
        + [["**all**", len(held), f"old stages {len(ledger['old'])} -> {len(ledger['old']) - len(held_old)}; "
                                  f"siblings {len(ledger['siblings'])} -> {len(ledger['siblings']) - len(held_sib)}"]])
    flagged = [r for r in rows if r["flags"]]
    sec["flags"] = _md_table(["stage", "lane", "tool", "class", "flag"],
                             [[r["stage"], r["lane"], r["tool"], r["class"], r["flags"]] for r in flagged]) \
        if flagged else ["No row is flagged."]
    sec["classes"] = _md_table(["class", "breaks the contract", "definition"],
                               [[c, "yes" if b else "no", d] for c, (b, d) in CLASSES.items()])
    return sec


def key_lt(a: str, b: str) -> bool:
    return stage_key(a) < stage_key(b)


def render_md(text: str, sections: dict) -> str:
    """Replace every `<!-- BEGIN name -->` ... `<!-- END name -->` block of the ledger with its generated lines."""
    for name, lines in sections.items():
        pattern = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(<!-- END {name} -->)", re.S)
        if not pattern.search(text):
            raise ValueError(f"none-ledger.md has no generated block {name!r}")
        text = pattern.sub(lambda m: m.group(1) + "\n".join(lines) + "\n" + m.group(2), text)
    return text


def outputs(data: dict | None = None) -> tuple:
    ledger = build_ledger(data)
    unresolved = [f"{r['stage']} | {r['lane']} | {r['tool']}: {r['flags']}" for r in ledger["rows"] if r["unresolved"]]
    unresolved += ledger["conflict_unresolved"]
    if unresolved:
        raise ValueError("unresolved flags (change the rule, or add an ACCEPTED entry or a CONFLICT_READINGS entry "
                         f"after a hand check; none_ledger.py docstring, BEFORE A WAVE LANDS, step 3), then run: "
                         f"{REGEN_LEDGER}\n  " + "\n  ".join(unresolved))
    return {
        LEDGER_TSV: ledger_tsv(ledger),
        LEDGER_MD: render_md(LEDGER_MD.read_text(), ledger_sections(ledger)),
        HOLDOUT: holdout_yaml(ledger),
    }, ledger


def stale_outputs(data: dict | None = None) -> list[str]:
    """The written files that differ from what `ledger` would write now (the staleness gate)."""
    files, _ = outputs(data)
    return [str(p.relative_to(ROOT)) for p, text in files.items() if not p.exists() or p.read_text() != text]


def cmd_ledger(args) -> None:
    data = load_census_json(Path(args.census_json))
    files, ledger = outputs(data)
    for path, text in files.items():
        path.write_text(text)
        print(f"wrote {path.relative_to(ROOT)}")
    held_old = [s for s in ledger["old"] if s in ledger["held"]]
    print(f"{len(ledger['rows'])} none rows; {len(ledger['held'])} trained stages held "
          f"({len(held_old)} old, {len(ledger['held']) - len(held_old)} siblings); "
          f"old DSL stages {len(ledger['old'])} -> {len(ledger['old']) - len(held_old)}")


def cmd_check(args) -> None:
    data = load_census_json(Path(args.census_json))
    problems = []
    if data["inputs"] != census_inputs_digest():
        problems.append(f"the census inputs moved since the census; run: {REGEN_CENSUS}")
    stale = stale_outputs(data)
    if stale:
        problems.append(f"stale: {stale}; run: {REGEN_LEDGER}")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("census, ledger, tsv and holdout are current")


def cmd_spotcheck(args) -> None:
    """Pick `n` rows at random, taking the classes in turn, and draw each row's stage afresh on held-out seeds
    401-800 (the training path, not the census) for a hand re-check. Prints the row, its class and reason, and
    `k` draws of its lane with the lane's answer count over those seeds."""
    import random

    import olympiad_data.generators  # noqa: F401
    from olympiad_data.language import create_spinner
    from olympiad_data.vocab import build_augmented_tokenizer

    global SEEDS
    _, ledger = outputs(load_census_json(Path(args.census_json)))
    rng = random.Random(args.seed)
    by_class: dict = collections.defaultdict(list)
    for r in ledger["rows"]:
        if re.fullmatch(args.stage_re or ".*", r["stage"]):
            by_class[r["class"]].append(r)
    for rows in by_class.values():
        rng.shuffle(rows)
    picked, classes = [], sorted(by_class)
    while len(picked) < args.n and any(by_class.values()):
        for c in classes:
            if by_class[c] and len(picked) < args.n:
                picked.append(by_class[c].pop())
    spinner = create_spinner(seed=0)
    _tok, formatter = build_augmented_tokenizer(tokenizer_name="HuggingFaceTB/SmolLM2-135M", verbose=False)
    SEEDS = range(401, 801)
    for i, r in enumerate(picked, 1):
        draws = [d for d in draw_stage(r["stage"], spinner, formatter) if d.get("lane") == r["lane"]]
        answers = collections.Counter(d["a"] for d in draws)
        print(f"## S{i:02d} {r['stage']} | {r['lane']} | {r['tool']} | class {r['class']} (breaks: {r['breaks']})")
        print(f"   why: {r['why']}")
        print(f"   seeds 401-800: {len(draws)} draws, {len(answers)} answers, modal {answers.most_common(1)}")
        for d in rng.sample(draws, min(args.k, len(draws))):
            print(f"   seed {d['seed']}: {d['q'][:300]}  ->  {d['a'][:120]}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("census", help="draw seeds 1-400 of every real stage of bands 2-84")
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--out", default=str(CENSUS))
    p.add_argument("--stages", nargs="*")
    p.add_argument("--resume", action="store_true", help="keep the stage files of an interrupted run (same inputs)")
    q = sub.add_parser("measure", help="measure the raw census into the committed census file")
    q.add_argument("--census", default=str(CENSUS))
    for name in ("ledger", "check"):
        q = sub.add_parser(name)
        q.add_argument("--census-json", default=str(CENSUS_JSON))
    q = sub.add_parser("spotcheck")
    q.add_argument("--census-json", default=str(CENSUS_JSON))
    q.add_argument("--n", type=int, default=30)
    q.add_argument("--k", type=int, default=4, help="draws shown per row")
    q.add_argument("--seed", type=int, default=20261106)
    q.add_argument("--stage-re", default="", help="only rows whose stage matches this regex (a new wave's rows)")
    args = parser.parse_args()
    {"census": cmd_census, "measure": cmd_measure, "ledger": cmd_ledger, "check": cmd_check,
     "spotcheck": cmd_spotcheck}[args.cmd](args)


if __name__ == "__main__":
    main()
