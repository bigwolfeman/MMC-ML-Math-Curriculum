"""Dump 3 draws (seeds 1, 2, 3; difficulty 1.0) of every never-attempted stage
for the COVERAGE-2 classifiers: generator, module file, problem_type, question,
answer, trace lines. One JSONL row per stage."""
import csv, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "src"))
import olympiad_data.generators  # noqa: F401,E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402

cov, out = sys.argv[1], sys.argv[2]


def _module_file(gen):
    """The first class in the generator's MRO defined in this repo (factory-made
    classes report module 'abc')."""
    for cls in type(gen).__mro__:
        mod = sys.modules.get(cls.__module__)
        path = Path(getattr(mod, "__file__", "") or "/").resolve()
        if ROOT in path.parents:
            return str(path.relative_to(ROOT))
    raise LookupError(f"no repo module for {type(gen)!r}")
with open(out, "w") as fh:
    for r in csv.DictReader(open(cov)):
        if r["bucket"] != "never attempted":
            continue
        gens = []
        for name in r["generators"].split(";"):
            if not name:
                continue
            gen = GeneratorRegistry.get(name)
            draws = []
            for seed in (1, 2, 3):
                p = gen.generate(difficulty=1.0, _rng=random.Random(seed))
                draws.append({"seed": seed, "problem_type": p.problem_type,
                              "question": p.question_template, "answer": p.answer,
                              "trace": [s.content for s in p.steps][:40]})
            gens.append({"generator": name, "module": _module_file(gen),
                         "draws": draws})
        fh.write(json.dumps({"stage": r["stage"], "band": int(r["band"]),
                             "sibling": r["sibling"] == "True", "generators": gens},
                            ensure_ascii=False, default=str) + "\n")
