"""P7: per-record mixing through the real CurriculumSampler + batcher.

Run from the repo root: ./.venv/bin/python docs/experiments/results/2026-09-26-dynamic-batching-padding/p7_mixing.py
Uses the fake variable-length shard manager from tests/datasets/test_batching.py.
"""
import sys, random
from collections import Counter, defaultdict
sys.path.insert(0, "src"); sys.path.insert(0, "tests/datasets")
import numpy as np
from scipy.stats import spearmanr
from test_batching import _sampler, _config

def run(cut_every_window: bool, min_fill: float = 0.5, hazard: float = 1.0 / 20, total: int = 200_000):
    dyn = _sampler(_config(max_tokens=2048, window_records=512, min_fill=min_fill), stage="3.9", seed=21)
    drawn_stage, drawn_cat, lens = Counter(), Counter(), defaultdict(list)
    orig = dyn.draw_records
    def draw(n):
        recs = orig(n)
        for r in recs:
            drawn_stage[str(r["stage"])] += 1; drawn_cat[r["category"]] += 1
            lens[str(r["stage"])].append(r["input_ids"].shape[0])
        return recs
    dyn.draw_records = draw
    em_stage, em_cat = Counter(), Counter()
    rng = random.Random(5)
    while dyn._batcher.records_drawn < total:
        b = dyn.next_training_batch(64)
        em_stage.update(str(s) for s in b.stages)
        em_cat.update({"current": b.current_count, "review": b.review_count, "preview": b.preview_count})
        if cut_every_window and dyn._batcher.pending_batches and rng.random() < hazard:
            # simulate a boundary: discard the rest of the window (tag change)
            dyn._batcher._window_stage = "boundary"
    D, E = sum(drawn_cat.values()), sum(em_cat.values())
    catdiff = {c: 100 * (em_cat[c] / E - drawn_cat[c] / D) for c in drawn_cat}
    stages = sorted(drawn_stage)
    ratio = [(em_stage[s] / E) / (drawn_stage[s] / D) for s in stages]
    mean_len = [np.mean(lens[s]) for s in stages]
    rho = spearmanr(mean_len, ratio).statistic
    return D, E, catdiff, rho, min(ratio), max(ratio), len(stages), (min(mean_len), max(mean_len)), dyn._batcher.records_discarded

for cut, mf, hz, tot in ((False, 0.5, 0, 200_000), (True, 0.5, 1/20, 200_000), (True, 0.0, 1/20, 200_000), (True, 0.5, 1/1200, 1_000_000)):
    D, E, catdiff, rho, lo, hi, ns, lr, disc = run(cut, mf, hz, tot)
    print(f"min_fill={mf} hazard={hz:.4f}", end=" ")
    print(f"cut={cut}: drawn={D} emitted={E} discarded={disc} stages={ns} mean_len_range=({lr[0]:.0f},{lr[1]:.0f}) "
          f"cat_diff_pp={ {k: round(v,3) for k,v in catdiff.items()} } spearman(len, emitted/drawn)={rho:.3f} ratio_range=({lo:.3f},{hi:.3f})")
