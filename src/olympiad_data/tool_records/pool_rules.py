"""Pool rules over the admitted rows of one admission run (W-ADM, 2026-11-07).

Admission judges every draw alone; these rules need the whole pool. They run in `admission.cmd_admit` after the
collision gate, in this order, and each one sees only the rows the rules before it kept:

  removal (a row leaves the pool with one reject code; `REMOVAL_CODES`)
    over_model_context    the trained row (Spec 03 §3.1 render, SmolLM2 tokenizer, `trained_tokens`) is longer than
                          the model context (`trained_form.model_context_limit`, the HF config's
                          `max_position_embeddings`, the number the trainer checks at startup). Always on.
    one_step_response     the weighted answer holds a numeral (a maximal run of digits) of more than N digits
                          (`--one-step-digits N`; maintainer ruling W1/W2 made pool-wide). OFF by default: measured
                          (`scripts/trace_design/pool_rule_census.py`), not ruled: at N = 5 it removes 2% or more
                          of 12 bands (W-ADM, 2026-11-07).
    duplicate_row         the same (question, program) pair is admitted more than once; the copy in the lowest
                          stage (curriculum order), then the lowest seed, lane and tool, is kept (`owner_key`).
                          Always on.
    body_cap              more than k rows of one lane and tool hold the same program (`--body-cap k`; decision D5).
                          OFF by default.
    distinct_share_floor  a lane and tool whose distinct programs are fewer than s of its rows (`--distinct-share
                          s`; decision D5). OFF by default.

  weight (a Lean row keeps its `answer_spans`, the places the RL reader and the tool scorer read; the trainer weighs
  `weight_spans` instead when a weight rule wrote one; `WEIGHT_RULES`)
    hypothesis_restated   a span whose text is the right-hand side of a conjunct `lhs = rhs` of the theorem's
                          conclusion while a hypothesis of the same theorem states `lhs = rhs` verbatim
                          (`(h3 : dist B C = 827) : dist B C = 827 ∧ …`): a copy, never weighed.
    one_outcome           a parting point (`verdict_diff`, and the parting part of `value_diff`/`pattern_diff`) in a
                          stage whose admitted Lean rows hold one outcome: the token never varies in the pool, so it
                          is not a decision. Its holes keep their weight.

  split (no row moves)
    split_key             every row gets the key of its held-out group: rows that share a bare question
                          (`core.record_format.bare_question`), a program, or a draw instance (`instances.instance_key`)
                          are one group, and the group's key is sha256 of its smallest bare question. The trainer holds
                          a row out when `int(split_key, 16) % holdout_modulus == 0` (`heldout_key`,
                          `datasets.tool_variants.is_heldout_row`), so no held-out question, program or instance is
                          ever a training row in any stage.

Every function here takes plain admitted rows (dicts) and returns its decisions; it never mutates a row. Admission
applies them (`admission.apply_pool_rules`) and the measurement script reads them, so the rule and its measurement
cannot differ.
"""
from __future__ import annotations

import collections
import hashlib
import re
from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from olympiad_data.core.record_format import bare_question

OVER_CONTEXT = "over_model_context"
ONE_STEP = "one_step_response"
DUPLICATE = "duplicate_row"
BODY_CAP = "body_cap"
DISTINCT_SHARE = "distinct_share_floor"
REMOVAL_CODES = (OVER_CONTEXT, ONE_STEP, DUPLICATE, BODY_CAP, DISTINCT_SHARE)

W_RESTATED = "hypothesis_restated"
W_ONE_OUTCOME = "one_outcome"
WEIGHT_RULES = (W_RESTATED, W_ONE_OUTCOME)

# The parting-point rules of `core.record_format.LEAN_ANSWER_RULES`: their spans hold a token where the row's
# statement parts from another outcome's.
PARTING_RULES = frozenset({"verdict_diff", "value_diff", "pattern_diff"})

SPLIT_KEY_HEX = 16


def stage_sort_key(stage: str) -> tuple:
    return tuple(int(p) for p in str(stage).split("."))


def band_of(stage: str) -> int:
    return int(str(stage).split(".")[0])


# ---------------------------------------------------------------- configuration

@dataclass(frozen=True)
class PoolRuleConfig:
    """The run's pool rules. `context_limit` 0 turns the length refusal off (tests only; `cmd_admit` always reads
    the model config). The three D5/W-GRP rules are off at their defaults (0)."""

    context_limit: int
    one_step_digits: int = 0
    body_cap: int = 0
    distinct_share: float = 0.0

    def __post_init__(self) -> None:
        if self.context_limit < 0 or self.one_step_digits < 0 or self.body_cap < 0:
            raise ValueError(f"pool rule limits must be >= 0: {self}")
        if not 0.0 <= self.distinct_share <= 1.0:
            raise ValueError(f"distinct_share must be in [0, 1], got {self.distinct_share}")

    def as_dict(self) -> dict:
        return {"context_limit": self.context_limit, "one_step_digits": self.one_step_digits,
                "body_cap": self.body_cap, "distinct_share": self.distinct_share}


# ---------------------------------------------------------------- row identity

def row_key(row: Mapping) -> tuple:
    """(stage, lane, seed, tool): one admitted row (the key the pool's checks use)."""
    return (str(row["stage"]), str(row["lane"]), int(row["seed"]), str(row["tool"]))


def owner_key(row: Mapping) -> tuple:
    """The order that picks the copy a removal rule keeps: lowest stage in curriculum order, then seed, lane, tool.
    The lowest stage is the first one any schedule trains, so the kept copy is the first exposure; the order reads
    nothing but the row, so it does not depend on the run's stage selection."""
    stage, lane, seed, tool = row_key(row)
    return (stage_sort_key(stage), seed, lane, tool)


def row_bare_question(row: Mapping) -> str:
    """The draw's question of a row: a dual lane's `Use Python.`/`Use Lean.` line removed (T-012)."""
    return bare_question(row["question"], row["tool"], bool(row.get("dual")))


# ---------------------------------------------------------------- removal rules

def over_context(rows: Sequence[Mapping], limit: int) -> Dict[int, str]:
    """{index: detail} of the rows whose trained form is longer than `limit` tokens. A row without
    `trained_tokens` raises: admission counts every admitted row (`add_trained_tokens`, `add_lean_answer`)."""
    if limit <= 0:
        return {}
    out = {}
    for i, r in enumerate(rows):
        if "trained_tokens" not in r:
            raise KeyError(f"admitted row {row_key(r)} has no trained_tokens")
        if int(r["trained_tokens"]) > limit:
            out[i] = f"{r['trained_tokens']} trained tokens > model context {limit}"
    return out


_DIGITS = re.compile(r"\d+")


def weighted_text(row: Mapping) -> str:
    """The text a row's answer weight sits on: a Python row's response; a Lean row's weighed spans of its program
    (`weight_spans` when a weight rule wrote them, else `answer_spans`), joined by a space."""
    if row["tool"] == "python":
        return row["response"]
    spans = row.get("weight_spans", row.get("answer_spans") or [])
    return " ".join(row["body"][a:b] for a, b in spans)


def longest_numeral(text: str) -> int:
    """The length of the longest maximal run of digits in `text` (0 when it has none): the W2 measure."""
    return max((len(m) for m in _DIGITS.findall(text)), default=0)


def one_step(rows: Sequence[Mapping], max_digits: int) -> Dict[int, str]:
    """{index: detail} of the rows whose weighted answer holds a numeral over `max_digits` digits (maintainer ruling
    W1/W2, 2026-10-05/06, made pool-wide: a weighted response must be predictable in one step; a True/False or
    verdict response holds no numeral). 0 turns the rule off."""
    if max_digits <= 0:
        return {}
    out = {}
    for i, r in enumerate(rows):
        n = longest_numeral(weighted_text(r))
        if n > max_digits:
            out[i] = f"weighted answer holds a {n}-digit numeral (> {max_digits})"
    return out


def duplicates(rows: Sequence[Mapping]) -> Dict[int, str]:
    """{index: detail} of every row whose (question, program) pair an earlier row by `owner_key` holds, within a
    stage and across stages. The question is the row's own (a dual lane's tool line included): two rows are a
    duplicate only when the model would see the same bytes."""
    groups: Dict[tuple, List[int]] = collections.defaultdict(list)
    for i, r in enumerate(rows):
        groups[(r["question"], r["body"])].append(i)
    out = {}
    for members in groups.values():
        if len(members) < 2:
            continue
        members.sort(key=lambda i: owner_key(rows[i]))
        owner = rows[members[0]]
        where = f"{owner['stage']}/{owner['lane']}/{owner['seed']}"
        for i in members[1:]:
            out[i] = f"same question and program as {where}"
    return out


def body_cap(rows: Sequence[Mapping], k: int) -> Dict[int, str]:
    """{index: detail} of the rows past the first `k` (by `owner_key`) that hold the same program in one
    (stage, lane, tool). 0 turns the rule off (decision D5)."""
    if k <= 0:
        return {}
    groups: Dict[tuple, List[int]] = collections.defaultdict(list)
    for i, r in enumerate(rows):
        groups[(r["stage"], r["lane"], r["tool"], r["body"])].append(i)
    out = {}
    for members in groups.values():
        if len(members) <= k:
            continue
        members.sort(key=lambda i: owner_key(rows[i]))
        for i in members[k:]:
            out[i] = f"{len(members)} rows of this lane hold this program; the cap keeps {k}"
    return out


def lane_distinct_share(rows: Sequence[Mapping]) -> Dict[tuple, Tuple[int, int]]:
    """(stage, lane, tool) -> (distinct programs, rows)."""
    bodies: Dict[tuple, set] = collections.defaultdict(set)
    count: Dict[tuple, int] = collections.Counter()
    for r in rows:
        key = (r["stage"], r["lane"], r["tool"])
        bodies[key].add(r["body"])
        count[key] += 1
    return {key: (len(bodies[key]), count[key]) for key in count}


def distinct_share(rows: Sequence[Mapping], floor: float) -> Dict[int, str]:
    """{index: detail} of every row of a (stage, lane, tool) whose distinct programs are fewer than `floor` of its
    rows (decision D5). 0 turns the rule off."""
    if floor <= 0:
        return {}
    shares = lane_distinct_share(rows)
    low = {key: v for key, v in shares.items() if v[0] < floor * v[1]}
    return {i: f"lane holds {low[k][0]} distinct programs in {low[k][1]} rows (< {floor:g})"
            for i, r in enumerate(rows) if (k := (r["stage"], r["lane"], r["tool"])) in low}


Rule = Callable[[Sequence[Mapping]], Dict[int, str]]


def removal_rules(cfg: PoolRuleConfig) -> List[Tuple[str, Rule]]:
    """The removal rules of `cfg`, in the order they run."""
    return [
        (OVER_CONTEXT, lambda rows: over_context(rows, cfg.context_limit)),
        (ONE_STEP, lambda rows: one_step(rows, cfg.one_step_digits)),
        (DUPLICATE, duplicates),
        (BODY_CAP, lambda rows: body_cap(rows, cfg.body_cap)),
        (DISTINCT_SHARE, lambda rows: distinct_share(rows, cfg.distinct_share)),
    ]


def apply_removals(rows: Sequence[Mapping], cfg: PoolRuleConfig) -> Dict[int, Tuple[str, str]]:
    """{index into `rows`: (code, detail)} of every row a removal rule takes out. Each rule sees the rows the rules
    before it kept, so every removed row has exactly one code."""
    removed: Dict[int, Tuple[str, str]] = {}
    for code, rule in removal_rules(cfg):
        alive = [i for i in range(len(rows)) if i not in removed]
        for j, detail in rule([rows[i] for i in alive]).items():
            removed[alive[j]] = (code, detail)
    return removed


# ---------------------------------------------------------------- weight rules (Lean)

_OPEN = "([{⟨"
_CLOSE = ")]}⟩"


def _top_level_splits(text: str, sep: str) -> List[int]:
    """Offsets of `sep` in `text` outside every bracket pair."""
    depth, out, i = 0, [], 0
    while i < len(text):
        ch = text[i]
        if ch in _OPEN:
            depth += 1
        elif ch in _CLOSE:
            depth -= 1
        elif depth == 0 and text.startswith(sep, i):
            out.append(i)
            i += len(sep)
            continue
        i += 1
    return out


def _parts(text: str, sep: str, base: int) -> List[Tuple[int, int]]:
    """(start, end) absolute offsets of the top-level `sep`-separated parts of `text` (which starts at `base`)."""
    cuts = _top_level_splits(text, sep)
    starts = [0] + [c + len(sep) for c in cuts]
    ends = cuts + [len(text)]
    return [(base + s, base + e) for s, e in zip(starts, ends)]


def _equation(text: str) -> Optional[Tuple[str, str]]:
    """(lhs, rhs) of `lhs = rhs` with one top-level ` = `, else None."""
    cuts = _top_level_splits(text, " = ")
    if len(cuts) != 1:
        return None
    return text[:cuts[0]], text[cuts[0] + 3:]


def theorem_parts(body: str) -> Optional[Tuple[List[str], List[Tuple[int, int]]]]:
    """([hypothesis propositions], [(start, end) of each top-level conjunct of the conclusion, offsets into `body`])
    of the `theorem t` line, or None when the body has none. A hypothesis is a binder group `(hN : prop)`."""
    pos = 0
    for line in body.split("\n"):
        if line.startswith("theorem t ") or line.startswith("theorem t:"):
            break
        pos += len(line) + 1
    else:
        return None
    if not line.endswith(" := by"):
        return None
    head = "theorem t"
    colon = _top_level_splits(line[len(head):], " : ")
    if not colon:
        return None
    binders = line[len(head):len(head) + colon[0]].strip()
    concl_start = len(head) + colon[0] + 3
    concl_end = len(line) - len(" := by")
    hyps = []
    for s, e in _parts(binders, " ", 0):
        group = binders[s:e]
        m = re.fullmatch(r"\(h\d+ : (.*)\)", group)
        if m:
            hyps.append(m.group(1))
    conjuncts = _parts(line[concl_start:concl_end], " ∧ ", pos + concl_start)
    return hyps, conjuncts


def restated_spans(body: str, spans: Sequence[Sequence[int]]) -> List[Tuple[int, int]]:
    """The spans (body offsets) that restate a hypothesis: a span that is exactly the right-hand side of a conjunct
    `lhs = rhs` of the conclusion while some hypothesis is `lhs = rhs`, character for character."""
    parsed = theorem_parts(body)
    if parsed is None:
        return []
    hyps, conjuncts = parsed
    stated = {eq for eq in (_equation(h) for h in hyps) if eq is not None}
    out = []
    for s, e in conjuncts:
        eq = _equation(body[s:e])
        if eq is None or eq not in stated:
            continue
        rhs_start = e - len(eq[1])
        for a, b in spans:
            if (a, b) == (rhs_start, e):
                out.append((a, b))
    return out


def one_outcome_stages(rows: Iterable[Mapping]) -> frozenset:
    """The stages whose admitted Lean rows hold exactly one `outcome`."""
    outcomes: Dict[str, set] = collections.defaultdict(set)
    for r in rows:
        if r["tool"] == "lean":
            outcomes[r["stage"]].add(r["outcome"])
    return frozenset(st for st, o in outcomes.items() if len(o) == 1)


def inside(span: Sequence[int], spans: Sequence[Sequence[int]]) -> bool:
    """True when `span` lies within one of `spans`."""
    return any(a <= span[0] and span[1] <= b for a, b in spans)


@dataclass(frozen=True)
class Reweight:
    """What the weight rules decided for one Lean row: the spans the trainer weighs and the rule(s) that removed
    weight, `+`-joined in `WEIGHT_RULES` order."""

    spans: Tuple[Tuple[int, int], ...]
    rule: str


def reweigh(rows: Sequence[Mapping], unpaired_spans: Callable[[int], Sequence[Sequence[int]]]) -> Dict[int, Reweight]:
    """{index: Reweight} of the Lean rows a weight rule changes. `unpaired_spans(i)` is the row's answer spans
    placed with no other outcome to part from (`ops.lean.answer_marks(..., paired=False)`: its holes only); it is
    called only for a parting-rule row of a one-outcome stage. A weight rule only removes weight: every kept span
    lies inside an answer span."""
    single = one_outcome_stages(rows)
    out = {}
    for i, r in enumerate(rows):
        if r["tool"] != "lean":
            continue
        spans = [tuple(s) for s in r["answer_spans"]]
        rules = []
        if r["stage"] in single and r["answer_rule"] in PARTING_RULES:
            kept = [tuple(s) for s in unpaired_spans(i)]
            if kept != spans:
                spans = kept
                rules.append(W_ONE_OUTCOME)
        restated = set(restated_spans(r["body"], spans))
        if restated:
            spans = [s for s in spans if s not in restated]
            rules.insert(0, W_RESTATED)
        if rules:
            if not all(inside(s, r["answer_spans"]) for s in spans):
                raise ValueError(f"{row_key(r)}: a weight rule placed a span outside the answer spans {r['answer_spans']}")
            out[i] = Reweight(tuple(spans), "+".join(rules))
    return out


# ---------------------------------------------------------------- held-out split

def question_split_key(question: str) -> str:
    """The split key of a lone question: sha256 of the bare question, `SPLIT_KEY_HEX` hex digits."""
    return hashlib.sha256(question.encode("utf-8")).hexdigest()[:SPLIT_KEY_HEX]


def heldout_key(split_key: str, holdout_modulus: Optional[int]) -> bool:
    """True when a row with this split key is held out (None: nothing is held out)."""
    if holdout_modulus is None:
        return False
    return int(split_key, 16) % int(holdout_modulus) == 0


def row_split_key(row: Mapping) -> str:
    """A row's `split_key`, or the key of its bare question when the pool was admitted before W-ADM (a row that
    shares no program or instance with another question is its own group, so the two agree on it)."""
    key = row.get("split_key")
    return str(key) if key else question_split_key(row_bare_question(row))


def split_keys(rows: Sequence[Mapping]) -> List[str]:
    """The split key of every row: rows linked by a shared bare question, program or instance form one group,
    keyed by its smallest bare question (`question_split_key`)."""
    parent: Dict[tuple, tuple] = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    questions = [row_bare_question(r) for r in rows]
    for r, q in zip(rows, questions):
        node = ("q", q)
        find(node)
        union(node, ("b", r["body"]))
        if r.get("instance"):
            union(node, ("i", r["instance"]))
    smallest: Dict[tuple, str] = {}
    for q in questions:
        root = find(("q", q))
        if root not in smallest or q < smallest[root]:
            smallest[root] = q
    return [question_split_key(smallest[find(("q", q))]) for q in questions]
