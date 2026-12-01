"""Importable core for math evaluation of a MORPH checkpoint.

Pure, model-agnostic pieces so they are unit-testable without a full model:

  - ``resolve_answer_ids``      : <|A|> / <|/A|> / eos token ids from a tokenizer
  - ``answer_region_span``      : [start, end) of the ANSWER content in an id seq
                                  (tokens strictly between <|A|> and <|/A|>)
  - ``prompt_boundary``         : prompt length = up to & incl. the <|A|> tag
  - ``teacher_forced_metrics``  : full-seq CE + answer-region CE / top-1 acc on a
                                  batch of [B,T] input_ids and [B,T,V] logits
  - ``score_gen_em``            : gen_em rate from generated texts vs gold answers

Record formats (``core.record_format``): the default is the ``<|S|>``/``<|A|>``
tag record, found by token ids. With a bound think_boxed ``RecordFormat`` the
answer is the content of the LAST balanced ``\\boxed{...}``, found by
character offsets through the same helpers the shards use
(``boxed_answer_mask``); the free-run prompt ends after ``think_open``
(``resolve_scratch_id``), the answer-given prompt ends before the first answer
token (``boxed_prompt_boundary``), and ``score_gen_em`` reads the last boxed
span with no raw-text fallback. Tag mode is unchanged byte for byte.

The MORPH-specific model construction, quant application, and the greedy
generation loop live in ``scripts/eval_math_checkpoint.py`` (the thin CLI),
which imports this module for the metric math.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

import torch
import torch.nn.functional as F

from olympiad_data.core.record_format import RecordFormat, last_boxed_span, token_answer_mask

ANSWER_OPEN = "<|A|>"
ANSWER_CLOSE = "<|/A|>"
SCRATCH_OPEN = "<|S|>"


# ----------------------------------------------------------------------------
# Token-id / span helpers
# ----------------------------------------------------------------------------
def resolve_answer_ids(tokenizer) -> Tuple[int, int, Optional[int]]:
    """Return (open_id, close_id, eos_id) for <|A|>, <|/A|>, eos.

    Uses the same augmented tokenizer the exporter used, so ids match the
    stored full-vocab input_ids exactly.
    """
    open_id = tokenizer.convert_tokens_to_ids(ANSWER_OPEN)
    close_id = tokenizer.convert_tokens_to_ids(ANSWER_CLOSE)
    unk = getattr(tokenizer, "unk_token_id", None)
    if open_id is None or close_id is None or open_id == unk or close_id == unk:
        raise ValueError(
            f"answer tags not in tokenizer vocab: {ANSWER_OPEN}={open_id} "
            f"{ANSWER_CLOSE}={close_id}"
        )
    eos_id = getattr(tokenizer, "eos_token_id", None)
    return int(open_id), int(close_id), (int(eos_id) if eos_id is not None else None)


def resolve_scratch_id(tokenizer, record_format: Optional[RecordFormat] = None) -> int:
    """Return the id for the <|S|> scratchpad-open tag (``think_open`` for think_boxed).

    This is the boundary for TRUE free-running evaluation: the prompt is the
    question up to and including <|S|>, and the model must generate the entire
    reasoning trace AND the answer — no gold scratchpad in the prompt. Contrast
    with ``prompt_boundary`` (answer-given-gold-reasoning), which is NOT a
    generation-of-reasoning measurement.
    """
    tag = SCRATCH_OPEN if record_format is None else record_format.think_open
    s_open = tokenizer.convert_tokens_to_ids(tag)
    unk = getattr(tokenizer, "unk_token_id", None)
    if s_open is None or s_open == unk:
        raise ValueError(f"scratch tag not in tokenizer vocab: {tag}={s_open}")
    return int(s_open)


def boxed_answer_mask(tokenizer, ids, record_format: RecordFormat) -> torch.Tensor:
    """bool [T]: the tokens of the boxed answer content of a think_boxed record.

    The ids are decoded and re-encoded with offsets; the re-encoding must
    reproduce the ids exactly (else this raises, rather than guess token
    positions). The answer is the last balanced ``\\boxed{...}`` span of the
    text (``core.record_format.last_boxed_span``) and a token belongs to it
    when its character range overlaps the content
    (``core.record_format.token_answer_mask``, the shard rule: a token that
    straddles a brace is inside). A record without a closed span raises.
    """
    seq = _to_list(ids)
    text = tokenizer.decode(seq)
    encoded = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    if list(encoded["input_ids"]) != seq:
        raise ValueError("decode/re-encode does not reproduce the record's ids; cannot place the answer by offsets")
    span = last_boxed_span(text, record_format.answer_open)
    if span is None:
        raise ValueError(f"no closed {record_format.config.answer_wrapper} span in {text[-120:]!r}")
    return torch.tensor(token_answer_mask(encoded["offset_mapping"], span), dtype=torch.bool)


def boxed_prompt_boundary(answer_mask) -> Optional[int]:
    """Answer-given prompt length for a think_boxed record: the index of the
    first answer token (the prompt ends before it, inside or just after
    ``\\boxed{``). ``None`` when the mask holds no answer token."""
    positions = torch.as_tensor(answer_mask, dtype=torch.bool).nonzero()
    return None if positions.numel() == 0 else int(positions[0, 0])


def scratch_boundary(ids, s_open_id: int) -> Optional[int]:
    """Free-running prompt length = index just past the first ``<|S|>`` tag.

    The prompt is ``ids[:boundary]`` (question + ``<|S|>`` trigger); the model
    must free-generate the full trace and the ``<|A|>answer<|/A|>`` block. This
    is the honest counterpart to ``prompt_boundary``. Returns ``None`` if there
    is no ``<|S|>`` tag in the sequence.
    """
    seq = _to_list(ids)
    try:
        s_pos = seq.index(s_open_id)
    except ValueError:
        return None
    return s_pos + 1


def _to_list(ids) -> List[int]:
    if isinstance(ids, torch.Tensor):
        return ids.detach().cpu().tolist()
    return list(ids)


def answer_region_span(
    ids, a_open_id: int, a_close_id: int
) -> Optional[Tuple[int, int]]:
    """Locate the answer content span in a token-id sequence.

    Returns ``[start, end)`` where ``ids[start:end]`` are the tokens strictly
    between the FIRST ``<|A|>`` and the first ``<|/A|>`` that follows it. If
    the close tag is absent, ``end`` extends to the sequence end. Returns
    ``None`` if ``<|A|>`` is not present.
    """
    seq = _to_list(ids)
    try:
        open_pos = seq.index(a_open_id)
    except ValueError:
        return None
    start = open_pos + 1
    end = len(seq)
    for j in range(start, len(seq)):
        if seq[j] == a_close_id:
            end = j
            break
    return (start, end)


def prompt_boundary(ids, a_open_id: int) -> Optional[int]:
    """Prompt length = index just past the first ``<|A|>`` tag.

    Mirrors the Olympiad eval convention of decoding the answer given the
    reasoning: the prompt is ``ids[:boundary]`` (everything up to AND including
    ``<|A|>``); generation must produce the answer content + ``<|/A|>``.
    Returns ``None`` if there is no ``<|A|>`` tag.
    """
    seq = _to_list(ids)
    try:
        open_pos = seq.index(a_open_id)
    except ValueError:
        return None
    return open_pos + 1


# ----------------------------------------------------------------------------
# Teacher-forced metrics
# ----------------------------------------------------------------------------
def teacher_forced_metrics(
    logits: torch.Tensor,
    input_ids: torch.Tensor,
    a_open_id: Optional[int],
    a_close_id: Optional[int],
    pad_id: Optional[int] = None,
    ignore_index: int = -100,
    answer_mask: Optional[torch.Tensor] = None,
) -> Dict[str, float]:
    """Full-sequence and answer-region teacher-forced metrics for a batch.

    Args:
        logits:    [B, T, V] next-token logits (position t predicts token t+1).
        input_ids: [B, T] token ids (full vocab).
        a_open_id / a_close_id: <|A|> / <|/A|> ids (tag records; unused, and
            may be None, when ``answer_mask`` is given).
        pad_id:    ids equal to this are excluded from the full-seq CE targets.
        ignore_index: target ids equal to this are excluded (defensive).
        answer_mask: bool [B, T], the answer tokens of think_boxed records
            (``boxed_answer_mask`` per row, padded with False). A row with no
            True counts as a doc without an answer.

    Returns dict with:
        tf_ce                 mean CE over all valid shifted positions
        tf_tokens             number of positions in tf_ce
        answer_ce             mean CE over answer-region target tokens
        answer_top1_acc       top-1 accuracy over answer-region target tokens
        answer_tokens         number of answer-region target tokens scored
        docs                  batch size
        docs_with_answer      docs where an <|A|> span was found
    """
    assert logits.dim() == 3 and input_ids.dim() == 2, (logits.shape, input_ids.shape)
    B, T, V = logits.shape
    assert input_ids.shape == (B, T), (input_ids.shape, (B, T))
    if answer_mask is None and (a_open_id is None or a_close_id is None):
        raise ValueError("teacher_forced_metrics needs the <|A|>/<|/A|> ids or an answer_mask")
    if answer_mask is not None and tuple(answer_mask.shape) != (B, T):
        raise ValueError(f"answer_mask shape {tuple(answer_mask.shape)} != input_ids shape {(B, T)}")

    logits = logits.float()

    tf_ce_sum = 0.0
    tf_tokens = 0
    ans_ce_sum = 0.0
    ans_correct = 0
    ans_tokens = 0
    docs_with_answer = 0

    for b in range(B):
        ids_b = input_ids[b]
        if T < 2:
            continue
        # Shifted teacher forcing: logits[:-1] predict ids[1:].
        pred = logits[b, :-1, :]                 # [T-1, V]
        tgt = ids_b[1:]                           # [T-1]
        valid = torch.ones(T - 1, dtype=torch.bool, device=logits.device)
        if pad_id is not None:
            valid &= tgt != pad_id
        valid &= tgt != ignore_index
        if valid.any():
            ce = F.cross_entropy(pred[valid], tgt[valid], reduction="sum")
            tf_ce_sum += float(ce.item())
            tf_tokens += int(valid.sum().item())

        if answer_mask is not None:
            # answer target token at absolute position t is predicted by
            # logits[t-1]; the mask may be non-contiguous only in principle
            # (a record has one boxed span), so select positions directly.
            positions = answer_mask[b].nonzero().flatten()
            positions = positions[positions >= 1]
            if positions.numel() == 0:
                continue
            docs_with_answer += 1
            a_pred = logits[b, positions - 1, :]
            a_tgt = ids_b[positions]
        else:
            span = answer_region_span(ids_b, a_open_id, a_close_id)
            if span is None:
                continue
            s, e = span
            # answer target token at absolute position t is predicted by logits[t-1];
            # only positions t in [1, T-1] and inside [s, e) count.
            lo = max(s, 1)
            hi = min(e, T)
            if hi <= lo:
                continue
            docs_with_answer += 1
            a_pred = logits[b, lo - 1 : hi - 1, :]   # [n, V]
            a_tgt = ids_b[lo:hi]                     # [n]
        keep = a_tgt != ignore_index
        if pad_id is not None:
            keep &= a_tgt != pad_id
        if not keep.any():
            continue
        a_pred = a_pred[keep]
        a_tgt = a_tgt[keep]
        ce = F.cross_entropy(a_pred, a_tgt, reduction="sum")
        ans_ce_sum += float(ce.item())
        ans_correct += int((a_pred.argmax(dim=-1) == a_tgt).sum().item())
        ans_tokens += int(a_tgt.numel())

    return {
        "tf_ce": (tf_ce_sum / tf_tokens) if tf_tokens else float("nan"),
        "tf_tokens": tf_tokens,
        "answer_ce": (ans_ce_sum / ans_tokens) if ans_tokens else float("nan"),
        "answer_top1_acc": (ans_correct / ans_tokens) if ans_tokens else float("nan"),
        "answer_tokens": ans_tokens,
        "docs": B,
        "docs_with_answer": docs_with_answer,
    }


def merge_tf_metrics(chunks: Sequence[Dict[str, float]]) -> Dict[str, float]:
    """Token-weighted merge of per-batch ``teacher_forced_metrics`` dicts."""
    tf_num = tf_den = 0.0
    a_num = a_den = 0.0
    a_correct = 0.0
    docs = docs_ans = 0
    for c in chunks:
        if c["tf_tokens"]:
            tf_num += c["tf_ce"] * c["tf_tokens"]
            tf_den += c["tf_tokens"]
        if c["answer_tokens"]:
            a_num += c["answer_ce"] * c["answer_tokens"]
            a_correct += c["answer_top1_acc"] * c["answer_tokens"]
            a_den += c["answer_tokens"]
        docs += c["docs"]
        docs_ans += c["docs_with_answer"]
    return {
        "tf_ce": (tf_num / tf_den) if tf_den else float("nan"),
        "tf_tokens": int(tf_den),
        "answer_ce": (a_num / a_den) if a_den else float("nan"),
        "answer_top1_acc": (a_correct / a_den) if a_den else float("nan"),
        "answer_tokens": int(a_den),
        "docs": docs,
        "docs_with_answer": docs_ans,
    }


# ----------------------------------------------------------------------------
# Generative exact-match scoring
# ----------------------------------------------------------------------------
def _norm_answer(s: Optional[str]) -> str:
    return (s or "").strip()


def score_gen_em(
    pred_texts: Sequence[str],
    gold_answers: Sequence[str],
    record_format: Optional[RecordFormat] = None,
) -> Dict[str, Any]:
    """gen_em from generated texts vs gold answer strings.

    Extraction mirrors Olympiad: pull content from ``<|A|>...<|/A|>`` tags in the
    generated text; if the model never emitted a close tag, fall back to the raw
    generated text. String-compare (stripped) to gold.

    With a think_boxed ``record_format`` the answer is the content of the last
    balanced ``\\boxed{...}`` (``grading.extract_answer_from_boxed``) and there is
    no raw-text fallback: no closed span means unanswerable (Spec 02 §3.4,
    ``no_answer``). For an answer-given prompt that ends inside the wrapper,
    pass the record's text from ``think_open`` on plus the generation, so the
    generation closes the span the prompt opened.
    """
    from olympiad_data.training.grading import extract_answer_from_boxed, extract_answer_from_tags

    n = len(pred_texts)
    correct = 0
    answerable = 0
    per: List[Dict[str, Any]] = []
    for pred, gold in zip(pred_texts, gold_answers):
        if record_format is not None:
            extracted = extract_answer_from_boxed(pred, record_format.answer_open)
            if extracted is not None:
                answerable += 1
            ok = extracted is not None and _norm_answer(extracted) == _norm_answer(gold) and _norm_answer(gold) != ""
            correct += int(ok)
            per.append({"pred": extracted, "gold": gold, "correct": bool(ok)})
            continue
        extracted = extract_answer_from_tags(pred)
        if extracted is None:
            # model may have generated bare answer content (prompt already
            # ended at <|A|>): treat the raw text (up to a close tag) as answer.
            extracted = pred.split(ANSWER_CLOSE)[0].strip()
        else:
            answerable += 1
        ok = _norm_answer(extracted) == _norm_answer(gold) and _norm_answer(gold) != ""
        correct += int(ok)
        per.append({"pred": extracted, "gold": gold, "correct": bool(ok)})
    return {
        "gen_em": (correct / n) if n else float("nan"),
        "num_correct": correct,
        "num_total": n,
        "answerable": answerable,
        "per_sample": per,
    }
