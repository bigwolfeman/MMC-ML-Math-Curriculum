"""Band 85 — the typed-IR bridge: real natural-language questions, our traces.

Every other band writes its own question. This one does not: the question is a
real GSM8K item in real prose, and the trace is rendered by
``olympiad_data.ir.render`` from a certified :class:`IRRecord`. No language model
authored a single trace line — the LLM in this pipeline only ever paraphrased
questions, and the executor is the only thing that computes.

**Why the band exists.** The synthetic curriculum teaches a question surface no
word problem takes (bands 12-84 ask "prose frame + ``key=value`` blob"), so a
model trained on it does not reliably route prose into the trace circuit. This
band supplies the surface it is missing, and supplies it grounded: each record
was certified by re-executing its DAG and perturbing every live fact.

**Contract compliance.** The pretraining contract wants trace SHAPE determined by
the question and answer VALUE not determined by it. Both hold here by
construction: a question maps to exactly one certified record, hence exactly one
trace, and the answer comes from executing the DAG rather than from anything
copyable out of the prose. The counterfactual pool is what keeps the answer from
being memorizable per question — same DAG shape, perturbed values, re-certified.

**Pool** (23,780 records, all the same ``IRRecord`` schema):

===========================  ======  =============================================
source                       rows    what it is
===========================  ======  =============================================
``gsm8k_ir.train``            3,032  GSM8K ``<<expr=result>>`` chains lifted to IR
``..._value_counterfactuals`` 18,059  6 perturbed variants per base, 99.3% accepted
``..._teacher_paraphrases``    2,689  Llama-3.2-3B reworded QUESTIONS, same IR
===========================  ======  =============================================

``gsm8k_compiler_augmented`` and ``gsm8k_paraphrase_pairs`` are deliberately NOT
loaded: they are unions of the three above (base+cf and base+paraphrase), so
adding them would double-count every base record.

**Substages split on chain depth**, which is the real difficulty gradient here —
the number of relations is the number of extraction steps the model must recover
from prose. 85.5 is the compute-replay lane: the IR header becomes the question,
so it drills the arithmetic without the extraction.

Token budget measured over the full pool with the 17 special tokens registered
and the dataset's trailing EOS counted: natural max 463, formal max 319, against
the 512 ceiling. **Zero records overflow**, so this band needs no exclusion
filter — but ``tests/generators/test_ir_bridge.py`` pins that, because a longer
source added later would silently start losing answer blocks to right-side
truncation.
"""

from __future__ import annotations

import json
import random as _random
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.cert_payload import encode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "IR_POOL_SOURCES",
    "depth_bucket",
    "load_ir_pool",
]


#: Repository-root-relative pool sources. Order is fixed so a seeded draw is
#: reproducible; appending a source shifts indices, which is why the tests pin
#: the pool size rather than trusting it.
#: All v3: the 2026-08-11 rebuild after D-20 (`convert_gsm8k.py` grounded
#: operands by numeric coincidence) and D-21 (the paraphrase build had no
#: fidelity gate). The v2 files remain on disk and must NOT be used -- 21.0% of
#: v2's base records carry a derivation that does not follow from the question.
IR_POOL_SOURCES: Tuple[str, ...] = (
    "data/ir/gsm8k_v3/gsm8k_ir.train.jsonl",
    "data/stage1_build/gsm8k_value_counterfactuals_v3.train.jsonl",
    "data/stage1_build/gsm8k_teacher_paraphrases_v3.train.jsonl",
)

#: Unions of the sources above -- loading either double-counts every base record.
_NEVER_LOAD: Tuple[str, ...] = (
    "data/stage1_build/gsm8k_compiler_augmented_v3.train.jsonl",
    "data/stage1_build/gsm8k_paraphrase_pairs.train.jsonl",
)

#: The d512 training ceiling and the base tokenizer every measurement uses.
_TOKEN_CEILING = 512
_TOKENIZER_NAME = "bigcode/starcoder2-15b"

#: Depth buckets by relation count -> substage. Counts are AFTER normalization
#: splits compound relations, which deepens chains: 7133 / 6576 / 4241 / 5813.
_DEPTH_BUCKETS: Tuple[Tuple[str, int, int], ...] = (
    ("shallow", 1, 2),
    ("medium", 3, 3),
    ("deep", 4, 4),
    ("deepest", 5, 10**6),
)


def _repo_root() -> Path:
    # src/olympiad_data/generators/ir_bridge.py -> repo root
    return Path(__file__).resolve().parents[3]


def depth_bucket(relation_count: int) -> str:
    """Name the depth lane a record belongs to."""

    for name, low, high in _DEPTH_BUCKETS:
        if low <= relation_count <= high:
            return name
    raise ValueError(f"no depth bucket for {relation_count} relations")


@lru_cache(maxsize=1)
def load_ir_pool() -> Dict[str, Tuple[Any, ...]]:
    """Load and bucket every certified IR record. Cached for the process.

    Raises rather than returning an empty pool: a band that silently generates
    nothing is worse than one that fails loudly at import of its first sample.
    """

    from olympiad_data.ir.normalize import (
        derivation_defect,
        normalize_for_curriculum,
    )
    from olympiad_data.ir.serialize import record_from_dict

    root = _repo_root()
    buckets: Dict[str, List[Any]] = {name: [] for name, _, _ in _DEPTH_BUCKETS}
    missing: List[str] = []
    defective = 0
    for source in IR_POOL_SOURCES:
        path = root / source
        if not path.exists():
            missing.append(source)
            continue
        with path.open() as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                raw = record_from_dict(json.loads(line))
                # A converter mis-parse still matches the GSM8K key on the base
                # instance and then ships a WRONG answer once the counterfactual
                # pass perturbs it. See `derivation_defect` for the evidence.
                if derivation_defect(raw) is not None:
                    defective += 1
                    continue
                # Normalize at load, not at draw: it is a pure function of the
                # record, so doing it per sample would recompute the same
                # answer millions of times. Bucketing uses the NORMALIZED
                # relation count, since the split is what the model sees.
                record = normalize_for_curriculum(raw)
                buckets[depth_bucket(len(record.relations))].append(record)
    if defective:
        print(
            f"[ir_bridge] dropped {defective} record(s) whose derivation does "
            "not follow from the question (convert_gsm8k.py operand grounding)",
            file=sys.stderr,
        )
    if missing:
        raise FileNotFoundError(
            "band 85 IR pool is incomplete; rebuild with "
            "scripts/convert_gsm8k_to_ir.py and the configs/data_build/ "
            f"pipeline. Missing: {missing}"
        )
    dropped = _drop_over_budget(buckets)
    if dropped:
        # Not silent: an over-budget record is an answerless training sample.
        print(
            f"[ir_bridge] dropped {dropped} record(s) whose natural view "
            f"exceeds the {_TOKEN_CEILING}-token ceiling",
            file=sys.stderr,
        )
    empty = [name for name, records in buckets.items() if not records]
    if empty:
        raise RuntimeError(f"band 85 depth lanes are empty: {empty}")
    return {name: tuple(records) for name, records in buckets.items()}


def _drop_over_budget(buckets: Dict[str, List[Any]]) -> int:
    """Remove records whose rendered document would lose its answer block.

    `SyntheticMathDataset` truncates from the RIGHT at 512 tokens and the
    answer block is last, so an overrun does not trim a decorative tail -- it
    deletes the answer and the 10-15x weighting riding on it.

    Every other band fixes this by shrinking the instance. Band 85 cannot: the
    instance is a real GSM8K problem, and deleting derivation lines to fit is
    the magic jump this band exists to avoid. Dropping the record is the only
    honest lever. Measured 2026-08-10: 17 of 23,780 (0.07%), all in the deepest
    lane, all in the natural view -- the formal view has zero.

    This tokenizes the pool once (batched, well under a second) rather than
    approximating with a character cap: a provably-safe char cap costs 3.3% of
    the pool and 21% of the deepest lane, which is the lane that matters most.
    """

    try:
        import transformers
    except ImportError as exc:  # pragma: no cover - transformers is a core dep
        raise RuntimeError(
            "band 85 cannot enforce its token budget without a tokenizer; "
            "refusing to ship possibly-answerless samples"
        ) from exc

    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.ir.views import ViewKind, render_view

    tokenizer = transformers.AutoTokenizer.from_pretrained(_TOKENIZER_NAME)
    tokenizer.add_special_tokens(create_special_tokens_dict())

    dropped = 0
    for name, records in buckets.items():
        texts = [render_view(record, ViewKind.NATURAL).text for record in records]
        encoded = tokenizer(texts, add_special_tokens=False)["input_ids"]
        # +1 for the EOS the dataset appends before truncating.
        keep = [
            record
            for record, ids in zip(records, encoded)
            if len(ids) + 1 <= _TOKEN_CEILING
        ]
        dropped += len(records) - len(keep)
        buckets[name] = keep
    return dropped


def _pool_for(buckets: Sequence[str]) -> Tuple[Any, ...]:
    pool = load_ir_pool()
    if len(buckets) == 1:
        return pool[buckets[0]]
    combined: List[Any] = []
    for name in buckets:
        combined.extend(pool[name])
    return tuple(combined)


class _IRBridgeGenerator(ProblemGenerator):
    """Map a per-sample RNG to one certified record and render one view."""

    _STAGE: str = ""
    _TYPE: str = ""
    _BUCKETS: Tuple[str, ...] = ()
    _VIEW: str = "natural"

    @property
    def stage(self) -> str:
        return self._STAGE

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [self._TYPE]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs: Any,
    ) -> Problem:
        from olympiad_data.ir.serialize import record_to_dict
        from olympiad_data.ir.views import ViewKind, render_view

        rng: _random.Random = kwargs.get("_rng", _random)
        pool = _pool_for(self._BUCKETS)
        record = pool[rng.randrange(len(pool))]
        doc = render_view(record, ViewKind(self._VIEW))

        # The view's `text` is a whole formatted document; the curriculum path
        # re-formats from question/steps/answer, so hand it the parts. Trace
        # lines come from the renderer, never from this module.
        steps = tuple(
            ReasoningStep(content=line)
            for line in _trace_lines(doc.text)
        )
        return Problem(
            question_template=doc.question,
            steps=steps,
            answer=record.answer,
            stage=self._STAGE,
            domain=self.domain,
            problem_type=self._TYPE,
            difficulty=1.0,
            # Deliberately unset. `_symbolic_answer_check` would compare these
            # to `answer` and grant C1 for a tautology; band 85's only route to
            # C1 is the IR battery re-executing the DAG (see certification/
            # ir_trace.py).
            numeric_answer=None,
            symbolic_answer=None,
            cert_payload=encode_cert_payload(record_to_dict(record)),
        )

    def generate_reasoning(
        self, problem_data: Dict[str, Any]
    ) -> Tuple[ReasoningStep, ...]:
        # The trace is a property of the certified record, not of a question
        # dict; `generate` renders it. Returning () here is not the band 58-62
        # ceremony bug -- there is no second construction path to fall back to.
        return ()

    def validate(self, problem: Problem) -> bool:
        if not problem.steps:
            return False
        last = problem.steps[-1].content
        return last.startswith("answer:") and str(problem.answer) in last


def _trace_lines(document: str) -> List[str]:
    """Pull the scratch-region lines back out of a rendered view document."""

    from olympiad_data.core.tokens import TokenConfig

    tokens = TokenConfig()
    start = document.index(tokens.scratch_start) + len(tokens.scratch_start)
    end = document.index(tokens.scratch_end)
    lines: List[str] = []
    for raw in document[start:end].strip().splitlines():
        text = raw.strip()
        if not text:
            continue
        # Strip the `<|i|> ` step token the view added; the formatter re-adds it.
        head, _, rest = text.partition(" ")
        lines.append(rest if head.startswith("<|") and head.endswith("|>") else text)
    return lines


@GeneratorRegistry.register("ir_bridge_gsm8k_85_1")
class IRBridgeShallow(_IRBridgeGenerator):
    """1-2 relation chains: one or two extraction steps out of real prose."""

    _STAGE = "85.1"
    _TYPE = "ir_bridge_shallow"
    _BUCKETS = ("shallow",)


@GeneratorRegistry.register("ir_bridge_gsm8k_85_2")
class IRBridgeMedium(_IRBridgeGenerator):
    """3-relation chains."""

    _STAGE = "85.2"
    _TYPE = "ir_bridge_medium"
    _BUCKETS = ("medium",)


@GeneratorRegistry.register("ir_bridge_gsm8k_85_3")
class IRBridgeDeep(_IRBridgeGenerator):
    """4-relation chains."""

    _STAGE = "85.3"
    _TYPE = "ir_bridge_deep"
    _BUCKETS = ("deep",)


@GeneratorRegistry.register("ir_bridge_gsm8k_85_4")
class IRBridgeDeepest(_IRBridgeGenerator):
    """5-8 relation chains: the deepest extraction GSM8K supplies."""

    _STAGE = "85.4"
    _TYPE = "ir_bridge_deepest"
    _BUCKETS = ("deepest",)


@GeneratorRegistry.register("ir_bridge_gsm8k_85_5")
class IRBridgeComputeReplay(_IRBridgeGenerator):
    """Compute-replay lane: the IR header IS the question.

    Extraction is removed and only the arithmetic remains, which is the same
    split as the synthetic bands' blob-style questions. Keeping it as its own
    lane (rather than mixing it into 85.1-85.4) means the extraction lanes stay
    measurable: a model that only learns this lane cannot hide behind them.
    """

    _STAGE = "85.5"
    _TYPE = "ir_bridge_compute_replay"
    _BUCKETS = ("shallow", "medium", "deep", "deepest")
    _VIEW = "formal"
