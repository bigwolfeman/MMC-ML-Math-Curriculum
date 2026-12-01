"""Measured gates for the 71-84 sibling stages (SIB_BRIEF item 3).

For each stage, seeds 1..N at difficulty 1.0 through the training path
(registry generator, then ``create_spinner(seed).spin_problem``, then the
formatter), this measures:

* ``distinct_q``        distinct questions (the grounded question states the whole
                        instance, so this is the distinct-instance count)
* ``distinct_a``        distinct answers
* ``modal``             modal answer share
* ``leak``              draws where a numeric answer field (label stripped, minus
                        and thousands separators folded) appears in the question as
                        a whole token; ``leak2`` counts only fields of 2+ characters
* ``collisions``        exact questions with more than one answer (must be 0)
* ``trace_nondet``      exact questions with more than one trace (must be 0)
* ``shapes``            per question template (numbers masked), the number of
                        distinct masked trace shapes; reported, not gated: a verdict
                        branch computed from the data is one question template with
                        two shapes, which the contract allows
* ``cert_fail``         draws that fail ``olympiad_certified`` certification
* ``tok_sc2``           worst DSL record length, StarCoder2 tokenizer + EOS (the
                        d512 512 ceiling), and ``tok_smol`` with SmolLM2

Usage:
    OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python \\
        scripts/audit_sibling_gates.py 71.11 71.12 --seeds 400 --json out.json
    ... scripts/audit_sibling_gates.py --all
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

_NUM = re.compile(r"^[−-]?\d[\d,]*(?:/\d[\d,]*)?(?:\.\d+)?$")


def _fold(text: str) -> str:
    return text.replace("−", "-").replace("−", "-")


def answer_fields(answer: str) -> list[str]:
    """Numeric values of an answer, labels stripped (``converges, L=−1`` -> ``-1``)."""
    body = answer.strip()
    if body.startswith("(") and body.endswith(")") or body.startswith("[") and body.endswith("]"):
        body = body[1:-1]
    out = []
    for field in re.split(r",\s+|;\s*", body):
        value = field.rsplit("=", 1)[-1].strip()
        value = _fold(value)
        if _NUM.match(value):
            out.append(value)
    return out


def in_question(value: str, question: str) -> bool:
    q = _fold(question)
    plain = value.replace(",", "")
    for v in {value, plain}:
        if re.search(r"(?<![\d/.])" + re.escape(v) + r"(?![\d/.])", q):
            return True
    return False


def template_key(question: str) -> str:
    return re.sub(r"\d+", "#", question)


def shape_key(lines: list[str]) -> str:
    return "\n".join(re.sub(r"\d+", "#", line) for line in lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stages", nargs="*")
    ap.add_argument("--all", action="store_true", help="every registered sibling stage")
    ap.add_argument("--seeds", type=int, default=400)
    ap.add_argument("--json")
    ap.add_argument("--no-cert", action="store_true")
    ap.add_argument("--no-tokens", action="store_true")
    args = ap.parse_args()

    import olympiad_data.generators  # noqa: F401
    from olympiad_data.certification.certifier import build_certification_report
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.generators.verified_goal_siblings import SIBLINGS
    from olympiad_data.language import create_spinner

    stages = sorted(SIBLINGS, key=lambda s: tuple(int(x) for x in s.split("."))) if args.all else args.stages
    tok_sc2 = tok_smol = None
    if not args.no_tokens:
        import transformers
        from olympiad_data.core.tokenizer import create_special_tokens_dict

        tok_sc2 = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
        tok_sc2.add_special_tokens(create_special_tokens_dict())
        sys.path.insert(0, str(Path(__file__).resolve().parent / "trace_design"))
        from sample_stage import build_tokenizer

        tok_smol, _ = build_tokenizer()
    formatter = ProblemFormatter()

    results = {}
    for stage in stages:
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if len(names) != 1:
            raise SystemExit(f"{stage}: expected one generator, found {names}")
        gen = GeneratorRegistry.get(names[0])
        by_q_answer: dict[str, set] = defaultdict(set)
        by_q_trace: dict[str, set] = defaultdict(set)
        shapes: dict[str, set] = defaultdict(set)
        answers: Counter = Counter()
        leak = leak2 = cert_fail = 0
        worst_sc2 = worst_smol = 0
        cert_errors: list[str] = []
        for seed in range(1, args.seeds + 1):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            spun = create_spinner(seed=seed).spin_problem(problem)
            text = formatter.format(spun).text
            question = text.split("\n<|S|>", 1)[0]
            lines = [s.content for s in problem.steps]
            answers[problem.answer] += 1
            by_q_answer[question].add(problem.answer)
            by_q_trace[question].add("\n".join(lines))
            shapes[template_key(question)].add(shape_key(lines))
            fields = answer_fields(problem.answer)
            hits = [f for f in fields if in_question(f, question)]
            leak += bool(hits)
            leak2 += bool([f for f in hits if len(f.replace("-", "")) >= 2])
            if not args.no_cert:
                report = build_certification_report(problem, policy="olympiad_certified")
                if not report.accepted:
                    cert_fail += 1
                    if len(cert_errors) < 3:
                        try:
                            report.raise_for_rejection()
                        except Exception as exc:  # the rejection text is the report's own
                            cert_errors.append(f"seed {seed}: {exc}")
            if tok_sc2 is not None:
                worst_sc2 = max(worst_sc2, len(tok_sc2(text, add_special_tokens=False)["input_ids"]) + 1)
                worst_smol = max(worst_smol, len(tok_smol(text, add_special_tokens=False)["input_ids"]) + 1)
        n = args.seeds
        modal_answer, modal_count = answers.most_common(1)[0]
        results[stage] = {
            "draws": n,
            "distinct_q": len(by_q_answer),
            "distinct_a": len(answers),
            "modal": round(modal_count / n, 4),
            "modal_answer": modal_answer,
            "leak": leak,
            "leak2": leak2,
            "collisions": sum(1 for v in by_q_answer.values() if len(v) > 1),
            "trace_nondet": sum(1 for v in by_q_trace.values() if len(v) > 1),
            "templates": len(shapes),
            "max_shapes_per_template": max(len(v) for v in shapes.values()),
            "cert_fail": None if args.no_cert else cert_fail,
            "cert_errors": cert_errors,
            "tok_sc2": worst_sc2 or None,
            "tok_smol": worst_smol or None,
        }
        r = results[stage]
        print(f"{stage}: q={r['distinct_q']} a={r['distinct_a']} modal={r['modal']:.3f} "
              f"leak={r['leak']} leak2={r['leak2']} coll={r['collisions']} nondet={r['trace_nondet']} "
              f"tmpl={r['templates']} shapes<={r['max_shapes_per_template']} cert_fail={r['cert_fail']} "
              f"sc2={r['tok_sc2']} smol={r['tok_smol']}", flush=True)
        for err in cert_errors:
            print("   ", err[:300])
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
