#!/usr/bin/env python3
"""Find generator / pipeline / certification metadata inside reasoning traces.

The trace between ``<|S|>`` and ``<|/A|>`` must be mathematics in the canonical
DSL. Anything that names the machinery that produced it -- the generator's
registry name, the stage index, the certification oracle, a builder branch
label -- is noise under the SNR theory and a memorisation handle the model can
key a whole stage off. ``given: family=verified_measure_80_7; ...`` survived
three earlier detector passes because each pass looked for one known pattern.

This audit cross-references, per stage, every identity string the pipeline
knows about the generator (registry name, class name, stage, ``cert_payload``
labels) against the rendered trace, on top of a vocabulary scan and a
constant-line scan. It is read-only.

Four buckets per stage:

  identity    a trace line contains a string the pipeline uses to name THIS
              generator: registry name, class name, family, check_id, leaf id,
              case label, the stage index embedded in an identifier, ...
  vocabulary  a trace line contains machinery vocabulary (verified_by, oracle,
              recompute, fixture, template, lane, manifest, payload, ...)
  technique   a trace line names a check/leaf op or the problem_type on a
              `route:`/`prove_leaf:` line. The contract says the trace SHOULD
              name its technique; listed for completeness, not a defect.
  identifier  a trace line contains a snake_case identifier that is not
              mathematical notation (x_1, P_r, log_2 are fine; finite_data,
              leaf_output, proof_leaf are not). Triage bucket: tactic labels
              such as angle_chase are canonical DSL and will appear here.
  constant    a trace line is byte-identical across every draw of the stage.
              Triage bucket: ceremony candidates.

Usage:
    python scripts/audit_trace_metadata.py                 # all stages
    python scripts/audit_trace_metadata.py --min-band 71 --max-band 84
    python scripts/audit_trace_metadata.py --stages 80.7,24.4 --draws 20
    python scripts/audit_trace_metadata.py --json out.json
"""
from __future__ import annotations

import argparse
import base64
import collections
import json
import random
import re
import sys

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner

TRACE_RE = re.compile(r"<\|S\|>(.*?)<\|/A\|>", re.S)
STEP_TOKEN_RE = re.compile(r"<\|\d\|>\s*")
STAGE_IN_IDENT_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*_\d{1,2}_\d{1,2}\b")
STAGE_WORD_RE = re.compile(r"\b(?:sub)?stage\s*\d", re.I)
HEX_RE = re.compile(r"\b[0-9a-f]{8,}\b")
# snake_case with letters on both sides of an underscore, at least 2 letters
# on each side of the first underscore: catches finite_data, leaf_output,
# proof_leaf, answer_bind; skips x_1, P_r, f_X, log_2, a_n, E_1.
IDENT_RE = re.compile(r"\b[A-Za-z]{2,}_[A-Za-z][A-Za-z0-9_]*\b")

VOCABULARY = [
    "family=", "family:", "substage", "problem_type", "registry", "generator",
    "builder", "renderer", "fixture", "template", "spin", "flavor", "variant",
    "manifest", "artifact", "offline", "payload", "verified_by", "verified_goal",
    "recompute", "certif", "oracle", "check_id", "prove_leaf", "leaf=",
    "finite_data", "declared", "answer_bind", "lane", "_exact", "_lite",
    "_v2", "v2_", "hash", "seed", "smoke", "debug", "placeholder", "todo",
    "lorem", "dummy",
]
VOCAB_RE = re.compile("|".join(re.escape(v) for v in VOCABULARY), re.I)

# cert_payload keys whose string values are machinery labels, not data
PAYLOAD_LABEL_KEYS = {
    "family", "check_id", "certifies_leaf", "substage", "case", "leaf",
    "lane", "route", "kind", "source", "template", "fixture", "theorem",
    "strategy", "problem_type", "generator", "variant",
}


def _payload_labels(problem) -> set[str]:
    payload = getattr(problem, "cert_payload", None)
    if not isinstance(payload, str):
        return set()
    text = payload.strip()
    try:
        if text.startswith("b64:"):
            text = base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8")
        data = json.loads(text)
    except Exception:
        return set()
    labels: set[str] = set()

    def walk(node, key=None):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, k)
        elif isinstance(node, list):
            for v in node:
                walk(v, key)
        elif isinstance(node, str) and key in PAYLOAD_LABEL_KEYS and len(node) >= 3:
            labels.add(node)

    walk(data)
    return labels


def _payload_ops(problem) -> set[str]:
    payload = getattr(problem, "cert_payload", None)
    if not isinstance(payload, str):
        return set()
    text = payload.strip()
    try:
        if text.startswith("b64:"):
            text = base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8")
        data = json.loads(text)
    except Exception:
        return set()
    ops: set[str] = set()

    def walk(node):
        if isinstance(node, dict):
            op = node.get("op")
            if isinstance(op, str) and len(op) >= 3:
                ops.add(op)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(data)
    return ops


def _trace_lines(text: str) -> list[str]:
    match = TRACE_RE.search(text)
    if not match:
        return []
    body = match.group(1)
    lines = []
    for raw in body.split("\n"):
        line = STEP_TOKEN_RE.sub("", raw).strip()
        if not line or line in ("<|/S|>", "<|A|>"):
            continue
        lines.append(line)
    return lines


def _identity_strings(stage: str, registry_name: str, gen, problem) -> dict[str, str]:
    """Strings the pipeline uses to name this generator -> label for the report."""
    out = {
        registry_name: "registry",
        type(gen).__name__: "class",
        stage.replace(".", "_"): "stage-index",
    }
    ptype = getattr(problem, "problem_type", None)
    if isinstance(ptype, str) and len(ptype) >= 4:
        out[ptype] = "problem_type"
    for label in _payload_labels(problem):
        out.setdefault(label, "payload-label")
    # A check/leaf op name printed on `route:`/`prove_leaf:` is the technique,
    # which the pretraining contract says the trace SHOULD name. Report it
    # under its own label so it is visible but not counted as identity.
    for op in _payload_ops(problem):
        out[op] = "technique"
    # short generic labels would match mathematics; keep only distinctive ones
    return {s: k for s, k in out.items() if len(s) >= 4 and not s.isdigit()}


def scan_stage(stage: str, draws: int, formatter, spinner) -> dict | None:
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    if not names:
        return None
    gen = GeneratorRegistry.get(names[0])
    per_draw_lines: list[list[str]] = []
    identity_hits: dict[str, set[str]] = collections.defaultdict(set)
    technique_hits: dict[str, set[str]] = collections.defaultdict(set)
    vocab_hits: dict[str, set[str]] = collections.defaultdict(set)
    ident_hits: dict[str, set[str]] = collections.defaultdict(set)
    for seed in range(draws):
        try:
            problem = gen.generate(_rng=random.Random(seed))
            text = formatter.format(spinner.spin_problem(problem)).text
        except Exception as exc:  # a stage that cannot build is a separate bug
            return {"stage": stage, "registry": names[0], "error": type(exc).__name__}
        lines = _trace_lines(text)
        per_draw_lines.append(lines)
        identities = _identity_strings(stage, names[0], gen, problem)
        for line in lines:
            for needle, label in identities.items():
                if needle in line:
                    bucket = technique_hits if label in ("technique", "problem_type") else identity_hits
                    bucket[f"{label}:{needle}"].add(line)
            for m in STAGE_IN_IDENT_RE.finditer(line):
                identity_hits[f"stage-index:{m.group(0)}"].add(line)
            if STAGE_WORD_RE.search(line):
                identity_hits["stage-word"].add(line)
            for m in HEX_RE.finditer(line):
                if re.search(r"[a-f]", m.group(0)):  # not a carry mask or a plain number
                    identity_hits[f"hash:{m.group(0)}"].add(line)
            for m in VOCAB_RE.finditer(line):
                vocab_hits[m.group(0).lower()].add(line)
            for m in IDENT_RE.finditer(line):
                ident_hits[m.group(0)].add(line)
    constant = []
    if per_draw_lines:
        first = set(per_draw_lines[0])
        for line in per_draw_lines[0]:
            if line in first and all(line in set(other) for other in per_draw_lines[1:]):
                constant.append(line)
    return {
        "stage": stage,
        "registry": names[0],
        "draws": len(per_draw_lines),
        "identity": {k: sorted(v)[:3] for k, v in identity_hits.items()},
        "technique": {k: sorted(v)[:3] for k, v in technique_hits.items()},
        "vocabulary": {k: sorted(v)[:3] for k, v in vocab_hits.items()},
        "identifier": {k: sorted(v)[:2] for k, v in ident_hits.items()},
        "constant": constant,
    }


def _stage_key(stage: str):
    return [int(x) for x in stage.split(".")]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--draws", type=int, default=8)
    parser.add_argument("--stages", help="comma-separated; default = all")
    parser.add_argument("--min-band", type=int, default=0)
    parser.add_argument("--max-band", type=int, default=99)
    parser.add_argument("--json", help="write the full per-stage report here")
    parser.add_argument("--quiet-identifiers", action="store_true",
                        help="do not print the identifier triage bucket")
    args = parser.parse_args()

    if args.stages:
        wanted = [s.strip() for s in args.stages.split(",") if s.strip()]
    else:
        wanted = sorted(
            (s for s, c in SUBSTAGE_CONFIGS.items()
             if "." in s and s.replace(".", "").isdigit()
             and args.min_band <= c.parent_stage <= args.max_band),
            key=_stage_key,
        )
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    rows = []
    for stage in wanted:
        row = scan_stage(stage, args.draws, formatter, spinner)
        if row is not None:
            rows.append(row)

    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    with_identity = [r for r in rows if r["identity"]]
    with_vocab = [r for r in rows if r["vocabulary"]]
    with_ident = [r for r in rows if r["identifier"]]

    print(f"{len(rows)} stages, {args.draws} draws each")
    print(f"  identity strings in trace : {len(with_identity):4d} stages")
    print(f"  machinery vocabulary      : {len(with_vocab):4d} stages")
    print(f"  snake_case identifiers    : {len(with_ident):4d} stages (triage)")
    print(f"  stages with constant lines: {sum(1 for r in rows if r['constant']):4d}")
    if errors:
        print(f"  failed to generate        : {[e['stage'] for e in errors]}")

    def band(r):
        return int(r["stage"].split(".")[0])

    for title, subset, key in (("IDENTITY", with_identity, "identity"),
                               ("VOCABULARY", with_vocab, "vocabulary")):
        print(f"\n== {title} hits by band")
        per_band = collections.Counter(band(r) for r in subset)
        print("  " + ", ".join(f"{b}:{n}" for b, n in sorted(per_band.items())))
        print(f"\n== {title} detail (first example per pattern)")
        for r in subset:
            for pattern, examples in sorted(r[key].items()):
                print(f"  {r['stage']:>6}  [{pattern}]  {examples[0][:140]}")

    if not args.quiet_identifiers:
        print("\n== IDENTIFIER triage: identifiers by number of stages that print them")
        counter = collections.Counter()
        example = {}
        for r in with_ident:
            for ident, ex in r["identifier"].items():
                counter[ident] += 1
                example.setdefault(ident, (r["stage"], ex[0]))
        for ident, n in counter.most_common():
            st, ex = example[ident]
            print(f"  {n:4d}  {ident:32s}  e.g. {st}: {ex[:110]}")

    if args.json:
        with open(args.json, "w") as f:
            json.dump({"draws": args.draws, "rows": rows, "errors": errors}, f, indent=1)
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
