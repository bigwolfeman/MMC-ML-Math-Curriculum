"""Tag-mode corpora and digests for tests/datasets/test_record_format_readers.py.

Not collected by pytest (leading underscore). Each ``*_digest`` function takes
the reader MODULE it exercises, so the same corpus runs through the module as
it was at HEAD 58a0a0d (before the think_boxed readers existed) and through
the current one. The golden digests in the test file were produced by these
functions on the HEAD modules; do not edit a corpus without re-capturing them
from HEAD, or the "tag mode is byte-identical" test silently re-baselines.
"""
from __future__ import annotations

import hashlib
import json
import random
from typing import Any, List

import torch

VIEWS_SEEDS = range(40)
LADDER_SEEDS = range(12)
MATH_EVAL_SEED = 20260927


def _sha(blob: str) -> str:
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def ir_surfaces(seeds) -> List[Any]:
    from olympiad_data.generators.word_problems import build_ir_problem

    return [build_ir_problem(random.Random(seed), f"golden{seed}") for seed in seeds]


def views_digest(views: Any) -> str:
    """Every view and answer-only view of 40 word problems (with alt surfaces)."""
    parts = []
    for surf in ir_surfaces(VIEWS_SEEDS):
        docs = list(views.render_views(surf.record, alt_record=surf.alt))
        docs += list(views.render_answer_only_views(surf.record, alt_record=surf.alt))
        for doc in docs:
            parts.append("\0".join([doc.view.value, doc.problem_id, doc.question, doc.text, doc.answer]))
    return _sha("\1".join(parts))


def ladder_digest(ladder: Any, views: Any) -> str:
    """Ladder prompts for every lane, scored on the gold completion (the view
    text after the prompt) and on a garbage completion."""
    items, texts = [], []
    for surf in ir_surfaces(LADDER_SEEDS):
        for lane in ladder.LADDER_LANES:
            item = ladder.build_ladder_item(surf.record, lane, seen_dag=bool(len(items) % 2))
            kind = views.ViewKind.FORMAL if lane == "formal_program" else views.ViewKind.NATURAL
            gold = views.render_view(surf.record, kind).text
            items.append(item)
            texts.append(gold[len(item.prompt):] if gold.startswith(item.prompt) else "NO-PREFIX")
            items.append(item)
            texts.append("<|0|> garbage\n<|/S|>\n<|A|>\n-1\n<|/A|>")
    metrics, rows = ladder.score_ladder_outputs(items, texts)
    return _sha(json.dumps([metrics, rows], sort_keys=True, default=str))


def math_eval_digest(math_eval: Any) -> str:
    """Tag-mode teacher-forced metrics on random batches plus gen_em scoring."""
    gen = torch.Generator().manual_seed(MATH_EVAL_SEED)
    out = []
    for batch in range(6):
        ids = torch.randint(0, 12, (3, 9), generator=gen)
        ids[batch % 3, 2] = 7
        ids[batch % 3, 5] = 8
        logits = torch.randn(3, 9, 12, generator=gen)
        out.append(math_eval.teacher_forced_metrics(logits, ids, 7, 8, pad_id=0 if batch % 2 else None))
    out.append(math_eval.merge_tf_metrics(out))
    texts = ["<|A|>42<|/A|>", "42", "x <|A|> 7 <|/A|> <|A|>8<|/A|>", "", "9<|/A|>", "\\boxed{5}", "<|A|>\n-3\n<|/A|>"]
    golds = ["42", "42", "8", "", "9", "5", "-3"]
    out.append(math_eval.score_gen_em(texts, golds))
    ids = [1, 2, 7, 3, 4, 8, 0]
    out.append([math_eval.answer_region_span(ids, 7, 8), math_eval.prompt_boundary(ids, 7),
                math_eval.scratch_boundary(ids, 2)])
    return _sha(json.dumps(out, sort_keys=True, default=repr))


def synthetic_digest(synthetic: Any, tokenizer: Any, formatted: List[Any]) -> str:
    """SyntheticMathDataset._tokenize on tag-format records."""
    dataset = synthetic.SyntheticMathDataset(
        tokenizer=tokenizer, curriculum_mixer=None, word_spinner=None, formatter=None, max_seq_len=512,
    )
    h = hashlib.sha256()
    for f in formatted:
        out = dataset._tokenize(f)
        for key in sorted(out):
            value = out[key]
            text = ",".join(str(int(v)) for v in value.tolist()) if torch.is_tensor(value) else str(value)
            h.update(key.encode() + b"=" + text.encode() + b";")
        h.update(b"\1")
    return h.hexdigest()


def token_weighter_digest(token_weights: Any, tokenizer: Any) -> str:
    """The weight tensor and the categories of the ID-based TokenWeighter."""
    weighter = token_weights.TokenWeighter(tokenizer)
    cats = {k: sorted(v) for k, v in weighter.token_categories.items()}
    return _sha(hashlib.sha256(weighter.weight_tensor.numpy().tobytes()).hexdigest() + repr(cats))
