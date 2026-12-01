"""Measured gates for a new sibling stage (SIB_BRIEF item 3), through the training path.

For each stage: seeds 1..N at difficulty 1.0, drawn exactly as the shard
builder draws (registry generator -> WordSpinner.spin_problem ->
ProblemFormatter.format), tokens counted with the Spec 02 SmolLM2 tokenizer of
`sample_stage.build_tokenizer`.

Gates printed per stage and per lane:

- instances: distinct instances. The key is `cert_payload["instance"]` when the
  generator puts one there (a canonical tuple of the drawn data), else the
  unspun question template with nothing masked.
- modal answer share: the largest share one DSL answer takes.
- answer in question: the DSL answer, and each `name=value` or `name = value`
  field value with its label stripped, found in the spun question as a whole
  token run (not inside a longer number). A label answer (no digit) is counted
  apart, because a question that lists the labels it accepts always contains
  them.
- collisions: one spun question with two DSL answers (fail), and one spun
  question with two DSL traces (fail).
- trace shape: per question template (numbers and single letters masked,
  `lanes.template_key`), the distinct op sequences, and whether the op
  sequence is a function of (template, `cert_payload["branch"]`). The branch is
  the data-computed case the trace follows (for example `det=0`); the gate
  fails when one (template, branch) pair has two op sequences.
- max DSL tokens: the largest formatted DSL record under SmolLM2 (Spec 02) and
  under StarCoder2 (the d512 seed, `test_token_budget_repair.py`); the 512
  ceiling binds both.

Usage:
    ./.venv/bin/python scripts/trace_design/sibling_gates.py 15.19 32.13 --seeds 400
    ... --json out.json    (machine-readable summary)

Exit status 1 when any hard gate fails (collision, shape, tokens > 512).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from lanes import template_key  # noqa: E402

CEILING = 512
_LABEL_FIELD = re.compile(r"[A-Za-z_][\w]*\s*=\s*")
_NUM = re.compile(r"[−-]?\d[\d,]*(?:\.\d+)?(?:/\d+)?")


def _payload(problem) -> dict:
    from olympiad_data.generators.cert_payload import decode_cert_payload

    data = decode_cert_payload(getattr(problem, "cert_payload", None))
    return data or {}


def _values(answer: str) -> list[str]:
    """The answer, and its field values with labels stripped."""
    out = [answer]
    stripped = _LABEL_FIELD.sub("", answer)
    if stripped != answer:
        out.append(stripped)
        out.extend(p.strip() for p in re.split(r",\s(?=[A-Za-z_]\w*\s*=)|;\s*", stripped) if p.strip())
    return [v for v in dict.fromkeys(out) if v]


def _in_question(value: str, question: str) -> bool:
    """`value` occurs in `question` and is not part of a longer number or word."""
    for m in re.finditer(re.escape(value), question):
        before = question[m.start() - 1] if m.start() > 0 else " "
        after = question[m.end()] if m.end() < len(question) else " "
        if value[:1].isdigit() and (before.isdigit() or before in ",./−-"):
            continue
        if value[-1:].isdigit() and (after.isdigit() or (after in ",./" and m.end() + 1 < len(question) and question[m.end() + 1].isdigit())):
            continue
        if value[:1].isalpha() and before.isalpha():
            continue
        if value[-1:].isalpha() and after.isalpha():
            continue
        return True
    return False


def starcoder_counter():
    """The d512 seed's tokenizer (StarCoder2 + the formatter's special tokens),
    the one `tests/generators/test_token_budget_repair.py` holds to 512."""
    import transformers
    from olympiad_data.core.tokenizer import create_special_tokens_dict

    tok = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    tok.add_special_tokens(create_special_tokens_dict())
    return lambda text: len(tok(text, add_special_tokens=False)["input_ids"]) + 1


def measure(stage: str, seeds: int, tokenizer, formatter, registry, sc_count=None) -> dict:
    from sample_stage import count, training_draw

    names = registry.for_stage(stage, instantiate=False)
    if not names:
        raise SystemExit(f"no generator registered for stage {stage!r}")
    # every generator the stage trains on (STYLE §6.5): a question two generators share with two answers is a
    # collision of the stage, which a generator-0-only measure cannot see
    gens = [registry.get(name) for name in names]
    rows = []
    for gen, seed in ((g, s) for g in gens for s in range(1, seeds + 1)):
        problem, spun = training_draw(gen, stage, seed)
        text = formatter.format(spun).text
        question = text.split("\n<|S|>", 1)[0]
        answer = text.rsplit("<|A|>", 1)[1].split("<|/A|>", 1)[0].strip("\n")
        trace = tuple(step.content for step in problem.steps)
        # The op label (Trace DSL op, or a computational step's operation label).
        ops = tuple(step.operation or step.content.split(":", 1)[0] for step in problem.steps)
        pay = _payload(problem)
        rows.append({
            "seed": seed,
            "lane": problem.problem_type,
            "question": question,
            "answer": answer,
            "trace": trace,
            "ops": ops,
            "template": template_key(problem.question_template),
            "instance": json.dumps(pay["instance"], sort_keys=True) if "instance" in pay else problem.question_template,
            "branch": str(pay.get("branch", "")),
            "tokens": count(tokenizer, text),
            "sc_tokens": sc_count(text) if sc_count else 0,
        })

    def summary(sub: list[dict]) -> dict:
        n = len(sub)
        answers = Counter(r["answer"] for r in sub)
        modal, modal_n = answers.most_common(1)[0]
        numeric = [r for r in sub if re.search(r"\d", r["answer"])]
        leak_num = sum(1 for r in numeric if any(_in_question(v, r["question"]) for v in _values(r["answer"]) if re.search(r"\d", v)))
        leak_label = sum(1 for r in sub if not re.search(r"\d", r["answer"]) and _in_question(r["answer"], r["question"]))
        return {
            "draws": n,
            "instances": len({r["instance"] for r in sub}),
            "distinct_answers": len(answers),
            "modal_answer": modal,
            "modal_share": round(modal_n / n, 4),
            "numeric_answers": len(numeric),
            "answer_in_question_numeric": leak_num,
            "label_answer_in_question": leak_label,
            "max_tokens": max(r["tokens"] for r in sub),
            "max_sc_tokens": max(r["sc_tokens"] for r in sub),
            "median_tokens": sorted(r["tokens"] for r in sub)[n // 2],
        }

    by_q: dict = defaultdict(set)
    by_q_trace: dict = defaultdict(set)
    for r in rows:
        by_q[r["question"]].add(r["answer"])
        by_q_trace[r["question"]].add(r["trace"])
    answer_collisions = sum(1 for v in by_q.values() if len(v) > 1)
    trace_collisions = sum(1 for v in by_q_trace.values() if len(v) > 1)
    repeated_questions = sum(1 for q, v in Counter(r["question"] for r in rows).items() if v > 1)

    shapes: dict = defaultdict(set)
    per_template: dict = defaultdict(set)
    for r in rows:
        shapes[(r["template"], r["branch"])].add(r["ops"])
        per_template[r["template"]].add(r["ops"])
    shape_failures = [
        {"template": t, "branch": b, "shapes": sorted(" ".join(s) for s in v)}
        for (t, b), v in shapes.items() if len(v) > 1
    ]
    lanes = sorted({r["lane"] for r in rows})
    out = {
        "stage": stage,
        "generators": list(names),
        "all": summary(rows),
        "lanes": {lane: summary([r for r in rows if r["lane"] == lane]) for lane in lanes},
        "answer_collisions": answer_collisions,
        "trace_collisions": trace_collisions,
        "repeated_questions": repeated_questions,
        "templates": len(per_template),
        "max_shapes_per_template": max(len(v) for v in per_template.values()),
        "branches": sorted({r["branch"] for r in rows}),
        "shape_failures": shape_failures,
        "largest_seed": max(rows, key=lambda r: r["tokens"])["seed"],
        "largest_lane": max(rows, key=lambda r: r["tokens"])["lane"],  # the seed alone does not name the draw (STYLE §6.5)
    }
    out["hard_fail"] = bool(answer_collisions or trace_collisions or shape_failures
                            or out["all"]["max_tokens"] > CEILING or out["all"]["max_sc_tokens"] > CEILING)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stages", nargs="+")
    ap.add_argument("--seeds", type=int, default=400)
    ap.add_argument("--json")
    args = ap.parse_args()

    from sample_stage import build_tokenizer, hold_machine_lock

    _lock = hold_machine_lock()  # noqa: F841
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.generators.registry import GeneratorRegistry
    tokenizer, formatter = build_tokenizer()
    sc = starcoder_counter()
    results = [measure(s, args.seeds, tokenizer, formatter, GeneratorRegistry, sc) for s in args.stages]
    failed = False
    for res in results:
        a = res["all"]
        print(f"== {res['stage']} ({', '.join(res['generators'])}) seeds 1-{args.seeds} of each generator, difficulty 1.0")
        print(f"   instances {a['instances']}  distinct answers {a['distinct_answers']}  modal {a['modal_share']:.3f} ({a['modal_answer']!r})")
        print(f"   answer-in-question: numeric {a['answer_in_question_numeric']}/{a['numeric_answers']}  label {a['label_answer_in_question']}/{a['draws'] - a['numeric_answers']}")
        print(f"   collisions: answer {res['answer_collisions']}  trace {res['trace_collisions']}  (repeated questions {res['repeated_questions']})")
        print(f"   shape: templates {res['templates']}  max op-sequences per template {res['max_shapes_per_template']}  branches {res['branches']}  (template, branch) failures {len(res['shape_failures'])}")
        print(f"   DSL tokens: SmolLM2 max {a['max_tokens']} (seed {res['largest_seed']} lane {res['largest_lane']})  median {a['median_tokens']}; StarCoder2 (d512) max {a['max_sc_tokens']}")
        for lane, s in res["lanes"].items():
            print(f"   lane {lane}: draws {s['draws']} instances {s['instances']} answers {s['distinct_answers']} modal {s['modal_share']:.3f} leak {s['answer_in_question_numeric']}/{s['numeric_answers']} max_tokens {s['max_tokens']}")
        for f in res["shape_failures"][:5]:
            print(f"   SHAPE FAIL {f}")
        print(f"   HARD GATES: {'FAIL' if res['hard_fail'] else 'PASS'}")
        failed |= res["hard_fail"]
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1, ensure_ascii=False))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
