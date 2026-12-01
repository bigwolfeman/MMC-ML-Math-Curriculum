"""Regenerate a fixed qualitative review sample. No model evaluation or training."""
import json
import random
from pathlib import Path
import hydra
from omegaconf import DictConfig
import olympiad_data.generators
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.curriculum.stages import get_stage_config
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.language import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner

@hydra.main(version_base=None, config_path='.', config_name='config')
def main(cfg: DictConfig):
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS)
    rows = []
    for stage in cfg.stages:
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            raise RuntimeError(f'No generator for {stage}')
        stage_cfg = get_stage_config(stage)
        for name in names:
            gen = GeneratorRegistry.get(name)
            for seed in cfg.seeds:
                random.seed(seed)
                problem = gen.generate(difficulty=cfg.difficulty,
                    max_digits=stage_cfg.max_digits, min_digits=stage_cfg.min_digits,
                    _rng=random.Random(seed))
                formatted = formatter.format(spinner.spin_problem_deterministic(problem, seed=seed))
                rows.append(dict(stage=stage, registry=name, seed=seed,
                    text=formatted.text, answer=str(problem.answer),
                    steps=[s.content for s in problem.steps]))
    with Path(cfg.output).open('w') as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False)+'\n')
    print(f'Regenerated {len(rows)} examples across {len(cfg.stages)} selected stages: {cfg.output}')

if __name__ == '__main__':
    main()
