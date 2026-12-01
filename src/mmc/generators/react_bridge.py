#!/usr/bin/env python3
"""ReAct-format bridge: real HF datasets → the unified decompose→observe→act→answer ritual.

WHY THIS EXISTS
---------------
The d512 model has an intact compute circuit (~0.99 gen_em on canonical olympiad math) but no
route from the NLP circuit into it. Fed a natural-language question it stays in NLP/template-fill
mode and fabricates arithmetic. The fix (the maintainer's framing) is a UNIVERSAL reasoning ritual: every
input — math OR common knowledge — is answered by first decomposing (`ask:`), restating what is
known (`given:`), acting (`resolve:`/`compute:`), then answering (`answer:`). Because the ritual
fires on *everything*, there is no "is this a math problem?" domain gate to misfire: a math
question phrased as prose still triggers decompose→act, and the quantitative content surfaced
during decomposition routes into the compute circuit.

The common-knowledge half of that ritual has to be trained on the REAL distribution, not synthetic
templates (synthetic coverage was the ceiling — see word_problems.py). So we wrap existing,
answer-verifiable HF datasets:

    - StrategyQA (wics/strategy-qa)   : multi-hop yes/no; ships an ordered `decomposition` (the
                                        plan, with #ref back-references) + self-contained `facts`
                                        (the observations) + boolean answer. Maps 1:1 to the ritual.
    - QASC      (allenai/qasc)        : 2-hop science MCQ; `fact1`+`fact2`→`combinedfact` is an
                                        explicit reasoning chain; verifiable `answerKey`.
    - GSM8K     (openai/gsm8k, train) : real-distribution math; `<<expr=result>>` calculator
                                        annotations are correct-by-construction compute steps.

DELIBERATE EXCEPTION to the pure-symbol scratchpad rule (see generators/CLAUDE.md): common-
knowledge ReAct traces carry natural-language content in `ask:`/`given:`/`resolve:` lines because
the domain IS natural-language knowledge — there is no symbolic form for "Genghis Khan had sixteen
children." We preserve *structural* canonicity (a shared, fixed atom grammar and step order) across
every domain, which is what kills the target-entropy problem; the *payload* is as symbolic as the
domain allows (fully symbolic on GSM8K math, NL on knowledge). This is an approved, intentional
split — do NOT "fix" the NL here into pseudo-symbols.

Rows are materialized once to data/react_sources/*.jsonl (scripts/materialize_react.py). Each
generator maps a per-doc RNG to a row (sampling with replacement across the finite corpus), so it
plugs into the standard export path (scripts/export_morph_shards.py → GeneratorRegistry →
WordSpinner[no-op on slot-free plain text] → ProblemFormatter → ShardManager._tokenize) unchanged.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from mmc.generators.base import Domain, Problem, ProblemGenerator, ReasoningStep
from mmc.generators.registry import GeneratorRegistry

# Canonical scratch operators (UTF-8; proper minus U+2212), matching word_problems.py / the math
# curriculum so GSM8K compute lines route through the same learned arithmetic circuit.
_TIMES, _DIV, _MINUS, _PLUS = "×", "÷", "−", "+"

_REPO_ROOT = Path(__file__).resolve().parents[3]
_SRC_DIR = _REPO_ROOT / "data" / "react_sources"

# Materialized-row cache (loaded once per process, lazily — import stays file-access-free so
# registration never depends on the data being present).
_CACHE: Dict[str, List[Dict[str, Any]]] = {}


def _load(name: str) -> List[Dict[str, Any]]:
    rows = _CACHE.get(name)
    if rows is None:
        path = _SRC_DIR / name
        if not path.exists():
            from mmc.core.local_data import LocalDataMissing

            raise LocalDataMissing(
                f"ReAct source {path} missing. Run scripts/materialize_react.py first "
                f"(pulls StrategyQA/QASC/GSM8K to data/react_sources/)."
            )
        with open(path) as f:
            rows = [json.loads(line) for line in f if line.strip()]
        if not rows:
            raise ValueError(f"ReAct source {path} is empty.")
        _CACHE[name] = rows
    return rows


def _step(content: str, op: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=op)


# ── GSM8K solution → canonical compute steps ────────────────────────────────────────────────
_CALC = re.compile(r"<<\s*([^=<>]+?)\s*=\s*([^=<>]+?)\s*>>")
_HASH = re.compile(r"####\s*(.+?)\s*$", re.MULTILINE)


def _canon_num(s: str):
    """Normalize a numeric string for equality (`$8,000` == `8000`; `60000.0` == `60000`)."""
    s = str(s).replace(",", "").replace("$", "").strip()
    try:
        f = float(s)
        if not math.isfinite(f):                 # inf/nan from a huge digit string → keep raw
            return s
        return int(f) if f == int(f) else round(f, 6)
    except (ValueError, OverflowError):
        return s


def _symbolize(expr: str) -> str:
    """`48/2` → `48 ÷ 2` ; `0.2*50` → `0.2 × 50` ; `100-50-30` → `100 − 50 − 30`.
    Spaces around operators match the math-curriculum scratch convention."""
    expr = expr.strip()
    expr = expr.replace("*", f" {_TIMES} ").replace("/", f" {_DIV} ")
    expr = expr.replace("-", f" {_MINUS} ").replace("+", f" {_PLUS} ")
    return re.sub(r"\s+", " ", expr).strip()


_OPSYM = {"*": _TIMES, "/": _DIV, "-": _MINUS, "+": _PLUS}
_TOK = re.compile(r"\d+\.?\d*|\.\d+|[-+*/()]")


def _var_names():
    import string
    letters = string.ascii_lowercase
    for c in letters:
        yield c
    for c1 in letters:
        for c2 in letters:
            yield c1 + c2


def _gsm8k_symbolic_trace(calc, answer):
    """Build a word_problems.py-style trace from GSM8K's <<expr=result>> chain:
        given:  extracted quantities (question literals -> vars a,b,c,...)
        goal:   the COMPOSED symbolic relationship (derived vars substituted back)
        <bare arithmetic>  one op per line, plain numbers — NO `compute:` tag, so it matches the
                           format the compute circuit already mastered (the maintainer: "let it do its thing")
        answer:
    Operations + operands come from the verified <<>> chain, so the (question -> given/goal) pairs
    are correct-by-construction; the model learns real extraction from correct labels (generic var
    names, exactly like word_problems). Returns list[ReasoningStep] or None if unparseable.
    """
    var_gen = _var_names()
    val2sym: Dict[str, str] = {}   # question-literal value -> var name
    res2sym: Dict[str, str] = {}   # compute result value -> its composed symbolic expr
    given: List[Tuple[str, str]] = []
    arith: List[str] = []
    for expr, result in calc:
        expr = expr.replace(",", "").replace("$", "")
        toks = _TOK.findall(expr)
        if not toks:
            return None
        sym_parts, num_parts = [], []
        for t in toks:
            if t[0].isdigit() or t[0] == ".":
                num_parts.append(t)
                if t in res2sym:                       # a prior result → substitute (parenthesized)
                    sym_parts.append(f"({res2sym[t]})")
                elif t in val2sym:                     # a literal already seen
                    sym_parts.append(val2sym[t])
                else:                                  # a new question literal
                    v = next(var_gen)
                    val2sym[t] = v
                    given.append((v, t))
                    sym_parts.append(v)
            else:
                sym = _OPSYM.get(t, t)
                sym_parts.append(sym)
                num_parts.append(sym)
        res2sym[result] = " ".join(sym_parts)
        arith.append(f'{" ".join(num_parts)} = {result}')
    if not given:                                       # nothing extractable (e.g. only prior refs)
        return None
    goal_expr = res2sym.get(calc[-1][1], "value")
    steps = [_step(f"given: {v} = {val}", "given") for v, val in given]
    steps.append(_step(f"goal: {goal_expr}", "goal"))
    steps += [_step(line, "arith") for line in arith]
    steps.append(_step(f"answer: {answer}", "answer"))
    return steps


# ---------------------------------------------------------------------------------------------
# v4 EXTRACTIVE GROUNDING (mechanism probe for RFFT-style named binding, Hu 2024 arXiv 2402.17709)
# Replace generic vars a,b,c with QUESTION-DERIVED names. Every name word is a verbatim question
# token (extractive → deterministic given the question → low conditional target entropy, so it stays
# "formal" in the SNR sense while carrying the NL semantic hook the a,b,c form severed). Rows where
# any compute-chain literal cannot be grounded to a question number-span are DROPPED, so labels are
# correct-by-construction: math from the verified <<>> chain, names from verified question substrings.
# ---------------------------------------------------------------------------------------------
# Stopwords: articles/prepositions/relatives/aux + high-frequency GSM8K verbs (a lightweight,
# tagger-free POS filter so prices like "$6 to make" don't get named "make"). If a number's window
# yields no content noun, the occurrence is skipped → the literal may go ungroundable → row dropped.
_STOP = {
    "for", "per", "of", "a", "an", "the", "each", "at", "in", "on", "and", "to", "more", "than",
    "as", "every", "that", "these", "those", "his", "her", "their", "she", "he", "it", "they",
    "them", "was", "were", "is", "are", "has", "have", "had", "will", "would", "can", "could",
    "does", "do", "with", "from", "by", "or", "but", "if", "then", "so", "how", "many", "much",
    "total", "number", "some", "any", "this", "there", "one", "two", "three", "four", "five",
    "six", "seven", "eight", "nine", "ten", "first", "second", "third", "times", "time", "other",
    "another", "also", "only", "up", "out", "off", "over", "all", "both", "worth",
    # relatives / conjunctions / prepositions that leak as junk names
    "which", "while", "whose", "when", "where", "who", "whom", "into", "about", "after", "before",
    "during", "being", "been", "because", "since", "until", "though", "although", "whether",
    # high-frequency GSM8K verbs (kill "make"/"sells"/"filled"/"cost"-as-name)
    "cost", "costs", "make", "makes", "made", "making", "sell", "sells", "sold", "buy", "buys",
    "bought", "spend", "spends", "spent", "pay", "pays", "paid", "eat", "eats", "ate", "use",
    "uses", "used", "get", "gets", "got", "give", "gives", "gave", "need", "needs", "needed",
    "want", "wants", "wanted", "take", "takes", "took", "fill", "fills", "filled", "put", "puts",
    "earn", "earns", "earned", "run", "runs", "ran", "went", "goes", "want", "left",
}
_QNUM = re.compile(r"\$?\d[\d,]*(?:\.\d+)?")
_WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")


def _first_noun(words: List[str]) -> List[str]:
    """Up to 2 content words from `words`, skipping leading stopwords, stopping at the next stop."""
    picked: List[str] = []
    for w in words[:6]:
        lw = w.lower()
        if lw in _STOP:
            if picked:
                break
            continue
        picked.append(lw)
        if len(picked) >= 2:
            break
    return picked


def _derive_name(question: str, literal: str, used: Dict[str, str]) -> Optional[str]:
    """Question-derived snake_case name for a compute-chain literal, or None if ungroundable.
    Finds a question number-span equal to `literal` (comma/`$`-insensitive) and takes up to 2
    content words FOLLOWING it (skipping leading stopwords). For `$`-prefixed amounts the referent
    noun is usually BEFORE the number ("<noun> for $N"), so fall back to the preceding content word.
    Every returned word is a verbatim question token; disambiguates on collision with a diff value."""
    target = _canon_num(literal)
    for m in _QNUM.finditer(question):
        if _canon_num(m.group(0)) != target:
            continue
        picked = _first_noun(_WORD.findall(question[m.end():]))
        if not picked and m.group(0).startswith("$"):
            # money amount with no trailing noun → take the nearest content noun BEFORE it
            before = list(reversed(_WORD.findall(question[:m.start()])))
            picked = _first_noun(before)[:1]
        if not picked:
            continue                # this occurrence had no usable noun → try the next match
        name = base = "_".join(picked)
        k = 2
        while name in used and used[name] != literal:
            name = f"{base}_{k}"
            k += 1
        return name
    return None


def _gsm8k_extractive_trace(calc, answer, question):
    """v4: same as _gsm8k_symbolic_trace but operands are question-derived names (see block above).
    Returns list[ReasoningStep], or None if unparseable OR any literal is ungroundable (row dropped)."""
    val2sym: Dict[str, str] = {}   # question-literal value -> derived name
    res2sym: Dict[str, str] = {}   # compute result value -> composed symbolic expr
    used: Dict[str, str] = {}      # derived name -> literal (collision disambiguation)
    given: List[Tuple[str, str]] = []
    arith: List[str] = []
    for expr, result in calc:
        expr = expr.replace(",", "").replace("$", "")
        toks = _TOK.findall(expr)
        if not toks:
            return None
        sym_parts, num_parts = [], []
        for t in toks:
            if t[0].isdigit() or t[0] == ".":
                num_parts.append(t)
                if t in res2sym:
                    sym_parts.append(f"({res2sym[t]})")
                elif t in val2sym:
                    sym_parts.append(val2sym[t])
                else:
                    name = _derive_name(question, t, used)
                    if name is None:
                        return None            # ungroundable literal → drop row (clean labels)
                    used[name] = t
                    val2sym[t] = name
                    given.append((name, t))
                    sym_parts.append(name)
            else:
                sym = _OPSYM.get(t, t)
                sym_parts.append(sym)
                num_parts.append(sym)
        res2sym[result] = " ".join(sym_parts)
        arith.append(f'{" ".join(num_parts)} = {result}')
    if not given:
        return None
    goal_expr = res2sym.get(calc[-1][1], "value")
    steps = [_step(f"given: {n} = {v}", "given") for n, v in given]
    steps.append(_step(f"goal: {goal_expr}", "goal"))
    steps += [_step(line, "arith") for line in arith]
    steps.append(_step(f"answer: {answer}", "answer"))
    return steps


class _ReActGenerator(ProblemGenerator):
    """Base: hold a finite materialized corpus; map a per-doc RNG to one row."""

    _SOURCE: str = ""      # jsonl filename in data/react_sources/
    _STAGE: str = ""
    _TYPE: str = ""

    @property
    def stage(self) -> str:
        return self._STAGE

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA  # bridge lives beside word_problems in the 2.9x extraction band

    @property
    def problem_types(self) -> List[str]:
        return [self._TYPE]

    # subclasses implement: build one (question, steps, answer_str) from a row
    def _build(self, row: Dict[str, Any]) -> Optional[Tuple[str, Tuple[ReasoningStep, ...], str]]:
        raise NotImplementedError

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs: Any,
    ) -> Problem:
        import random as _random
        rng: _random.Random = kwargs.get("_rng", _random)
        rows = _load(self._SOURCE)
        # sample with replacement; skip rows that fail to build (bad/empty solutions) deterministically.
        # Cap is high because extractive GSM8K (v4) drops ~2/3 of rows as ungroundable → per-row build
        # success ~31%; 128 tries makes an all-fail draw negligible (0.69^128 ≈ 1e-19) over a big export.
        for _ in range(128):
            row = rows[rng.randrange(len(rows))]
            built = self._build(row)
            if built is not None:
                question, steps, answer = built
                return Problem(
                    question_template=question,
                    steps=steps,
                    answer=answer,
                    stage=self._STAGE,
                    domain=self.domain,
                    problem_type=self._TYPE,
                    difficulty=1.0,
                    numeric_answer=None,
                    symbolic_answer=answer,
                )
        raise RuntimeError(f"{self._TYPE}: 8 consecutive rows failed to build (corpus malformed?)")

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        return ()

    def validate(self, problem: Problem) -> bool:
        if not problem.steps:
            return False
        last = problem.steps[-1].content
        return last.startswith("answer:") and str(problem.answer) in last


@GeneratorRegistry.register("react_strategyqa")
class StrategyQAReAct(_ReActGenerator):
    """Multi-hop yes/no common-knowledge → ask(decomposition)/given(facts)/answer ritual."""
    _SOURCE = "strategyqa.jsonl"
    _STAGE = "2.96"
    _TYPE = "react_strategyqa"

    def _build(self, row):
        decomp = [d.strip() for d in row.get("decomposition", []) if d and d.strip()]
        facts = [f.strip() for f in row.get("facts", []) if f and f.strip()]
        if not decomp or not facts:
            return None
        ans = "yes" if row["answer"] else "no"
        steps: List[ReasoningStep] = []
        for d in decomp:
            steps.append(_step(f"ask: {d}", "ask"))
        for f in facts:
            steps.append(_step(f"given: {f}", "given"))
        steps.append(_step("goal: yes|no", "goal"))
        steps.append(_step(f"answer: {ans}", "answer"))
        return row["question"].strip(), tuple(steps), ans


@GeneratorRegistry.register("react_qasc")
class QASCReAct(_ReActGenerator):
    """2-hop science MCQ → ask/given(fact1,fact2)/resolve(combinedfact)/answer ritual."""
    _SOURCE = "qasc.jsonl"
    _STAGE = "2.97"
    _TYPE = "react_qasc"

    def _build(self, row):
        f1, f2 = row.get("fact1", "").strip(), row.get("fact2", "").strip()
        comb = row.get("combinedfact", "").strip()
        ans = row.get("answer_text", "").strip()
        q = (row.get("formatted_question") or row.get("question", "")).strip()
        if not (f1 and f2 and ans and q):
            return None
        steps = [
            _step(f"ask: {row.get('question', '').strip()}", "ask"),
            _step(f"given: {f1}", "given"),
            _step(f"given: {f2}", "given"),
        ]
        if comb:
            steps.append(_step(f"resolve: {comb}", "resolve"))
        steps.append(_step("goal: select", "goal"))
        steps.append(_step(f"answer: {ans}", "answer"))
        return q, tuple(steps), ans


@GeneratorRegistry.register("react_gsm8k")
class GSM8KReAct(_ReActGenerator):
    """Real GSM8K train → ask(decompose)/compute(<<>> chain, canonical symbols)/answer ritual.
    Compute steps are the calculator annotations — correct-by-construction, verified arithmetic."""
    _SOURCE = "gsm8k_train.jsonl"
    _STAGE = "2.98"
    _TYPE = "react_gsm8k"

    def _build(self, row):
        sol = row.get("solution", "")
        calc = [(e, r.replace("$", "").replace(",", "").strip()) for e, r in _CALC.findall(sol)]
        m = _HASH.search(sol)
        if not calc or not m:
            return None
        ans = m.group(1).replace("$", "").replace(",", "").strip()
        # CORRECT-BY-CONSTRUCTION GATE: the final compute must land on the answer. ~6.3% of GSM8K
        # solutions finish the algebra in un-annotated prose (no <<>>), which would leave the chain
        # short of the answer — a magic jump. Drop those; keep only chains that reach the answer.
        if _canon_num(calc[-1][1]) != _canon_num(ans):
            return None
        q = row["question"].strip()
        # v4: extractive named binding (question-derived operand names). Drops rows with any
        # ungroundable literal so labels stay correct-by-construction. (v3 generic-var variant:
        # _gsm8k_symbolic_trace — kept above for A/B reproducibility.)
        steps = _gsm8k_extractive_trace(calc, ans, q)
        if steps is None:
            return None
        return q, tuple(steps), ans


# =============================================================================================
# PaD (Program-aided Distillation) arms — teacher = HRM-Text-1B, oracle-verified GSM8K traces.
# Shared source: data/react_sources/hrm_pad_flat.jsonl (one row per kept completion:
# {question, gold, completion}). Arm A converts the teacher CoT → canonical named-DSL; arm B
# lightly cleans the teacher CoT and keeps it. SAME verified completions → clean A/B on
# representation only. Both end in a canonical `answer: N` so one probe scores both.
# =============================================================================================
_ARITH = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*([+\-*/x×÷])\s*(\d[\d,]*(?:\.\d+)?)\s*=\s*\$?(\d[\d,]*(?:\.\d+)?)")
_OPNORM = {"*": "*", "x": "*", "×": "*", "/": "/", "÷": "/", "+": "+", "-": "-"}
_OPFN = {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
         "*": lambda a, b: a * b, "/": lambda a, b: (a / b if b else None)}


def _verify_step(a: str, op: str, b: str, res: str) -> bool:
    """Oracle: is `a op b == res` (within teacher rounding tolerance)? The _ARITH regex is
    greedy over prose and mis-captures spurious triples (e.g. HRM's `$12 * 5/6 = $10` yields a
    bogus `5 ÷ 6 = 10`). A false bare-arith line is CONTRADICTORY signal — the compute circuit
    already knows 5÷6≠10 — so it must never reach arm A. 1% rel tolerance absorbs HRM's rounded
    intermediates (`0.83 × 12 = 10`) while rejecting genuine parse errors (off by 10-1000×)."""
    try:
        fa, fb, fr = float(a), float(b), float(res)
    except (ValueError, OverflowError):
        return False
    fn = _OPFN.get(op)
    if fn is None:
        return False
    exp = fn(fa, fb)
    if exp is None or not math.isfinite(exp):
        return False
    return abs(exp - fr) <= 1e-2 * max(1.0, abs(fr))


def _parse_arith_chain(text: str) -> List[Tuple[str, str, str, str]]:
    """Extract ordered binary arithmetic steps `(a, op, b, result)` from teacher CoT prose.
    HRM writes explicit per-step arithmetic (`16 - 7 = 9`, `9 * 2 = 18`) — those ARE the
    bare-compute lines the compute circuit already owns. Each step is oracle-verified
    (`_verify_step`); regex mis-parses that assert false arithmetic are dropped so arm A's
    DSL never contains a line contradicting the compute circuit (15.9% of raw triples were
    false on the HRM corpus — measured 2026-07-09)."""
    chain: List[Tuple[str, str, str, str]] = []
    for m in _ARITH.finditer(text):
        a, op, b, res = m.groups()
        op = _OPNORM.get(op)
        if op is None:
            continue
        a, b, res = a.replace(",", ""), b.replace(",", ""), res.replace(",", "")
        if not _verify_step(a, op, b, res):
            continue
        chain.append((a, op, b, res))
    return chain


def _pad_dsl_steps(question: str, chain, gold: str):
    """Arm A: teacher arithmetic chain → canonical given:/goal:/bare-arith/answer named-DSL.
    Operand names via question-grounding (_derive_name); ungroundable → generic `v{n}` fallback
    (NO drop — arm A must cover the SAME questions as arm B for a fair comparison). answer=gold
    (oracle-guaranteed). Returns steps or None if no chain."""
    if not chain:
        return None
    val2sym: Dict[str, str] = {}
    res2sym: Dict[str, str] = {}
    used: Dict[str, str] = {}
    given: List[Tuple[str, str]] = []
    arith: List[str] = []

    def operand_sym(t: str) -> str:
        if t in res2sym:
            return f"({res2sym[t]})"
        if t in val2sym:
            return val2sym[t]
        name = _derive_name(question, t, used)
        if name is None:
            name = f"v{len(given) + 1}"          # generic fallback keeps coverage == arm B
        used[name] = t
        val2sym[t] = name
        given.append((name, t))
        return name

    for a, op, b, res in chain:
        sa, sb = operand_sym(a), operand_sym(b)
        sym = _OPSYM.get(op, op)
        res2sym[res] = f"{sa} {sym} {sb}"
        arith.append(f"{a} {sym} {b} = {res}")
    if not given:
        return None
    steps = [_step(f"given: {n} = {v}", "given") for n, v in given]
    goal_expr = res2sym.get(chain[-1][3])
    if goal_expr and _canon_num(chain[-1][3]) == _canon_num(gold):   # clean single composed goal
        steps.append(_step(f"goal: {goal_expr}", "goal"))
    steps += [_step(line, "arith") for line in arith]
    steps.append(_step(f"answer: {gold}", "answer"))
    return steps


_BOXED_TAIL = re.compile(r"(?i)(?:so|thus|therefore|hence)?[,\s]*.*?\\boxed\{[^}]*\}.*$")
_ANS_TAIL = re.compile(r"(?i)\bthe\s+(?:final\s+)?answer\s+is\b.*$")


def _pad_cot_steps(completion: str, gold: str):
    """Arm B: light-clean teacher CoT — drop the boxed/'answer is' tail (replaced by a canonical
    `answer: N`), strip leading mid-word fragments, split into per-sentence steps. Preserves the
    natural-language routing signal (the whole point of arm B). Returns steps or None."""
    t = completion.strip()
    t = _BOXED_TAIL.sub("", t)
    t = _ANS_TAIL.sub("", t).strip()
    lines = [l.strip() for l in re.split(r"\n+", t) if l.strip()]
    if len(lines) <= 1:
        lines = [s.strip() for s in re.split(r"(?<=[.]) +", t) if s.strip()]
    # drop a leading mid-word fragment (HRM completions can begin after the prompt cut, e.g. "ute.")
    while lines and len(lines[0]) < 8 and not re.search(r"\d", lines[0]):
        lines.pop(0)
    lines = [l for l in lines if len(l) > 2]
    if not lines:
        return None
    steps = [_step(l, "cot") for l in lines]
    steps.append(_step(f"answer: {gold}", "answer"))
    return steps


class _PadGSM8K(_ReActGenerator):
    """Base for the two PaD arms; both read the flat HRM-verified corpus (one row/completion).
    DISTINCT stage ids (2.981/2.982) so `export_morph_shards.py --stages 2.98X` targets ONE arm —
    _make_doc picks randomly among a stage's generators, so the arms must not share a stage id."""
    _SOURCE = "hrm_pad_flat.jsonl"

    def _steps_for(self, question, completion, gold):
        raise NotImplementedError

    def _build(self, row):
        gold = str(row["gold"])
        q = row["question"].strip()
        steps = self._steps_for(q, row["completion"], gold)
        if steps is None:
            return None
        return q, tuple(steps), gold


@GeneratorRegistry.register("react_gsm8k_pad_dsl")
class GSM8KPadDSL(_PadGSM8K):
    """Arm A: HRM CoT → canonical named-DSL (given:/goal:/bare-arith/answer)."""
    _STAGE = "2.981"
    _TYPE = "react_gsm8k_pad_dsl"

    def _steps_for(self, question, completion, gold):
        return _pad_dsl_steps(question, _parse_arith_chain(completion), gold)


@GeneratorRegistry.register("react_gsm8k_pad_cot")
class GSM8KPadCoT(_PadGSM8K):
    """Arm B: light-cleaned teacher natural-language CoT + canonical answer."""
    _STAGE = "2.982"
    _TYPE = "react_gsm8k_pad_cot"

    def _steps_for(self, question, completion, gold):
        return _pad_cot_steps(completion, gold)
