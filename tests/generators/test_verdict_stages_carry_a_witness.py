"""A yes/no answer is one bit, and one bit cannot be graded.

`gen_em` is exact match on the `<|A|>` block. On a stage whose answer is `yes`
or `no`, a model that has learned nothing scores **50%** — the metric cannot
distinguish reasoning from a coin flip, and the 10-15x answer-token weighting
lands on a single token that carries almost no information.

The 2026-07-25 answer-shape census found 13 such stages across 1088. Five sit in
the immediate path of the run resuming at 32.5, and those five now answer with a
**certificate**: the verdict followed by the quantity that decides it.

    32.11  yes,c=(2,−3)          | no,det_t=17
    33.1   yes,det=30            | no,k=1
    33.5   yes,Av=[6,−2]         | no,r=[0,4]
    33.6   yes,AP=[[6,−8],[0,8]] | no,R=[[−12,−6],[18,18]]
    33.11  yes,m=(4,8)           | no,m=(2,−16)

This is the cheap half of the AIME-shaped-metric problem: a witness is a short
string, so exact match grades it exactly as cheaply as a number, but producing
one requires the work. No second grading channel is needed.

Two properties have to hold and neither is visible to `strict_grounding`:

1. **The witness must vary.** A constant witness reintroduces the coin flip
   with extra characters.
2. **The witness must be independently recomputable.** The certification oracle
   derives it from `cert_payload` without consulting the generator's string, so
   a generator that computed the wrong witness fails certification rather than
   certifying its own mistake. That is asserted by round-tripping every draw
   through `build_certification_report`.

Non-uniqueness is the trap here. In 32.11's dependent-column lane the
coefficients are NOT unique — `t = m·c1 + 0·c2 = (m−k·j)·c1 + j·c2` for any j —
so an unconstrained coefficient witness would be exactly the unlearnable target
noise this audit exists to remove. The convention (a redundant c2 gets
coefficient 0) is declared in the trace and enforced below.
"""
from __future__ import annotations

import random
import re
from collections import Counter
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 400

# stage -> the witness keys it may use, by verdict.
WITNESS_KEYS = {
    "32.11": {"yes": ("c",), "no": ("det_t",)},
    "33.1": {"yes": ("det",), "no": ("k",)},
    "33.5": {"yes": ("Av",), "no": ("r",)},
    "33.6": {"yes": ("AP",), "no": ("R", "detP")},
    "33.11": {"yes": ("m",), "no": ("m",)},
}

# Stages whose deciding fact used to be printed in the question. These were
# not coin flips -- they were strictly worse. Reading one labelled field
# (`distinct=True`, `p=3/2`) scored 100% over 400 draws, so a perfect score was
# available without doing anything. Removing the field is the load-bearing fix;
# the witness is what stops the remaining verdict being one guessable bit.
#
# `LEAK_FIELDS` is the regression guard: if the field ever returns to the
# question, the stage is instantly 100% copyable again and no answer-shape or
# guessability check would notice, because the answer distribution stays wide.
LEAK_FIELDS = {
    "71.4": ("distinct=",),
    "71.6": ("distinct=",),
    # The exponent/ratio must be read off the series notation (`Σ_(n≥1)1/n^(3/2)`),
    # not handed over pre-extracted as `p=3/2`.
    "71.7": ("p=", "r="),
    # Same defect, different band. 52.6.3 and 71.7 teach the same test, so they
    # now share an answer format -- a model that learns one should transfer.
    "52.6.3": ("p=",),
}

# 71.7 draws from two fixed lanes (6 ratios, 5 exponents), so its answer space
# is genuinely smaller than the 15 the other stages clear.
# 34.3 answers over a 4-row truth table. Since ruling R-2 (2026-10-05) no
# formula is constant, so the reachable answers are exactly 9: `trues` 1-3 when
# equivalent, and 6 (mismatch count, first row) pairs with 2-4 mismatches (one
# mismatching row makes phi or psi a tautology). The generator draws the count
# first, so all 9 appear; 9 is the whole space, not a margin
# (test_one_answer_r2.py pins the counts).
MIN_DISTINCT = {"71.7": 10, "34.3": 9}

# Stages whose verdict words are not yes/no. Same contract, different labels.
OTHER_VERDICTS = {
    # 71.4/71.6: the shared limit when the subsequences agree, the signed
    # separation when they do not. Both already sat on the trace unused.
    "71.4": {"converges": ("L",), "diverges": ("gap",)},
    "71.6": {"converges": ("L",), "diverges": ("gap",)},
    # 71.7: the margin that decides the gate, or the sum itself when the
    # geometric series has one (the trace already derives `Σ=1/(1−r)`).
    "71.7": {"converges": ("p−1", "S"), "diverges": ("p−1", "r−1")},
    "52.6.3": {"converges": ("p−1",), "diverges": ("p−1",)},
    # 34.8: refuting ∀ means exhibiting a counterexample; establishing it means
    # having checked every element. Follows the pattern 34.9 already used.
    "34.8": {"true": ("checked",), "false": ("x",)},
    # 42.2: the edge count a d-regular graph must have, or the odd handshake
    # sum that refutes it. Both were already computed and thrown away.
    "42.2": {"feasible": ("m",), "rejected": ("nd",)},
    # 34.3: phi used to be hardcoded to (P->Q), so the whole generator had
    # only 4 possible instances and variant->answer was a perfect lookup
    # table. Fixing THAT (drawing phi/psi from the formula grammar) still
    # left the verdict a bare bit -- "equivalent"/"not_equivalent" is one bit
    # even when phi varies. equivalent carries the per-instance true-row
    # count; not_equivalent carries the mismatch COUNT plus the first
    # falsifying assignment (the count is load-bearing, not decorative: the
    # witness-only form measured a 55.2% single-slot shortcut conditioned on
    # variant=converse -- see test_no_single_question_slot_predicts_34_3).
    "34.3": {"equivalent": ("trues",), "not_equivalent": ("mismatches",)},
    # 35.8: R used to always be a total-order chain, so "positive" never
    # showed a genuinely partial (incomparable-pair) structure. Fixing that
    # still left a bare bit; partial_order now carries the poset's width
    # (max antichain -- the very feature that stopped being 1 every time),
    # not_partial_order carries which invariant is false and its witness.
    "35.8": {"partial_order": ("width",), "not_partial_order": ("fails",)},
}


def _generator(stage: str):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    return GeneratorRegistry.get(names[0])


def _answers(stage: str, draws: int = DRAWS):
    gen = _generator(stage)
    for seed in range(draws):
        problem = gen.generate(_rng=random.Random(seed))
        yield seed, problem, str(problem.answer)


@pytest.mark.parametrize("stage", sorted(WITNESS_KEYS))
def test_answer_is_a_verdict_followed_by_a_witness(stage):
    for seed, _problem, answer in _answers(stage):
        verdict, sep, witness = answer.partition(",")
        assert sep, f"{stage} seed {seed}: bare verdict with no witness: {answer!r}"
        assert verdict in ("yes", "no"), f"{stage} seed {seed}: {answer!r}"
        key = witness.split("=", 1)[0]
        assert key in WITNESS_KEYS[stage][verdict], (
            f"{stage} seed {seed}: unexpected witness key {key!r} in {answer!r}"
        )
        assert "=" in witness and witness.split("=", 1)[1], (
            f"{stage} seed {seed}: witness has no value: {answer!r}"
        )


@pytest.mark.parametrize("stage", sorted(WITNESS_KEYS))
def test_witness_varies_within_each_verdict(stage):
    """A constant witness is the coin flip again, with extra characters."""
    by_verdict: dict[str, set[str]] = {"yes": set(), "no": set()}
    for _seed, _problem, answer in _answers(stage):
        verdict, _, witness = answer.partition(",")
        by_verdict[verdict].add(witness)
    for verdict, witnesses in by_verdict.items():
        assert len(witnesses) >= 10, (
            f"{stage}: only {len(witnesses)} distinct witnesses under "
            f"{verdict!r}: {sorted(witnesses)[:5]}"
        )


@pytest.mark.parametrize("stage", sorted(WITNESS_KEYS))
def test_both_verdicts_still_occur(stage):
    verdicts = {a.partition(",")[0] for _s, _p, a in _answers(stage)}
    assert verdicts == {"yes", "no"}, (stage, verdicts)


@pytest.mark.parametrize("stage", sorted(WITNESS_KEYS))
def test_answer_space_is_no_longer_guessable(stage):
    """Two answers before this change; a modal-answer guesser scored 50%."""
    answers = [a for _s, _p, a in _answers(stage)]
    distinct = set(answers)
    assert len(distinct) >= 40, (stage, len(distinct))
    modal = max(answers.count(a) for a in distinct) / len(answers)
    assert modal <= 0.35, f"{stage}: modal answer covers {modal:.0%} of draws"


@pytest.mark.parametrize("stage", sorted(WITNESS_KEYS))
def test_oracle_recomputes_the_witness_independently(stage):
    """The oracle derives the witness from cert_payload, not from the answer.

    This is what stops a generator certifying its own arithmetic mistake: if the
    two disagree on any field of the certificate, certification fails.
    """
    gen = _generator(stage)
    for seed in range(200):
        problem = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(
            problem, policy="olympiad_certified", use_z3=False
        )
        assert report.accepted, (stage, seed, problem.answer, report.achieved_level)


def test_span_membership_coefficients_are_the_declared_canonical_ones():
    """The dependent lane has infinitely many coefficient pairs; pin the one.

    Without the `u=0` convention this witness would be non-unique, which is the
    same unlearnable-target defect the rest of this audit removes.
    """
    checked = 0
    for seed, problem, answer in _answers("32.11"):
        lines = " | ".join(step.content for step in problem.steps)
        if "span=line(c1)" not in lines or not answer.startswith("yes"):
            continue
        checked += 1
        assert re.fullmatch(r"yes,c=\(−?\d+(?:/\d+)?,0\)", answer), (
            f"seed {seed}: redundant column must take coefficient 0: {answer!r}"
        )
    assert checked > 30, checked


def test_span_membership_witness_reconstructs_the_target():
    """The coefficients must actually produce the target -- not just be unique."""
    for seed, problem, answer in _answers("32.11", draws=300):
        if not answer.startswith("yes"):
            continue
        given = problem.steps[0].content
        vectors = re.findall(r"\[(−?\d+),(−?\d+)\]", given)
        assert len(vectors) == 3, (seed, given)
        (c1, c2, target) = [
            tuple(int(v.replace("−", "-")) for v in pair) for pair in vectors
        ]
        s_str, u_str = re.fullmatch(r"yes,c=\((.+),(.+)\)", answer).groups()
        s_coef = Fraction(s_str.replace("−", "-"))
        u_coef = Fraction(u_str.replace("−", "-"))
        combo = (
            s_coef * c1[0] + u_coef * c2[0],
            s_coef * c1[1] + u_coef * c2[1],
        )
        assert combo == target, (
            f"seed {seed}: {answer} does not reconstruct {target}: got {combo}"
        )


# --------------------------------------------------------------------------
# Stages with non-yes/no verdict words, same certificate contract
# --------------------------------------------------------------------------

@pytest.mark.parametrize("stage", sorted(OTHER_VERDICTS))
def test_other_verdict_stages_carry_a_witness(stage):
    for seed, _problem, answer in _answers(stage):
        verdict, sep, witness = answer.partition(",")
        assert sep, f"{stage} seed {seed}: bare verdict: {answer!r}"
        assert verdict in OTHER_VERDICTS[stage], f"{stage} seed {seed}: {answer!r}"
        key = witness.split("=", 1)[0]
        assert key in OTHER_VERDICTS[stage][verdict], (
            f"{stage} seed {seed}: unexpected witness {key!r} in {answer!r}"
        )


@pytest.mark.parametrize("stage", sorted(OTHER_VERDICTS))
def test_other_verdict_stages_are_not_guessable(stage):
    answers = [a for _s, _p, a in _answers(stage)]
    distinct = set(answers)
    assert len(distinct) >= MIN_DISTINCT.get(stage, 15), (stage, len(distinct))
    modal = max(answers.count(a) for a in distinct) / len(answers)
    assert modal <= 0.35, f"{stage}: modal answer covers {modal:.0%} of draws"


@pytest.mark.parametrize("stage", sorted(LEAK_FIELDS))
def test_the_deciding_field_is_not_printed_in_the_question(stage):
    """The answer must not be readable off a labelled field.

    This is the defect that made these stages worth 100% rather than 50%: the
    question stated `distinct=True` and the answer was `diverges`, a rename.
    A guessability check cannot catch its return -- once a witness is attached
    the answer distribution looks healthy whether or not the verdict is copied.
    """
    for seed, problem, _answer in _answers(stage):
        for field in LEAK_FIELDS[stage]:
            assert field not in problem.question_template, (
                f"{stage} seed {seed}: deciding field {field!r} is back in the "
                f"question: {problem.question_template}"
            )


@pytest.mark.parametrize("stage", sorted(LEAK_FIELDS))
def test_the_verdict_alone_does_not_determine_the_answer(stage):
    """Both verdicts must occur, and neither may carry a constant witness.

    A witness that never varies within a verdict re-creates the one-bit answer
    with extra characters attached.
    """
    by_verdict: dict[str, set[str]] = {}
    for _seed, _problem, answer in _answers(stage):
        verdict, _, witness = answer.partition(",")
        by_verdict.setdefault(verdict, set()).add(witness)
    assert len(by_verdict) >= 2, (stage, by_verdict)
    for verdict, witnesses in by_verdict.items():
        assert len(witnesses) >= 3, (
            f"{stage}: verdict {verdict!r} carries only {len(witnesses)} "
            f"distinct witnesses: {sorted(witnesses)}"
        )


@pytest.mark.parametrize("stage", sorted(OTHER_VERDICTS))
def test_other_verdict_oracles_recompute_the_witness(stage):
    gen = _generator(stage)
    for seed in range(150):
        problem = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(
            problem, policy="olympiad_certified", use_z3=False
        )
        assert report.accepted, (stage, seed, problem.answer, report.achieved_level)


def test_forall_counterexample_is_the_least_one():
    """An arbitrary counterexample would be a non-unique target."""
    gen = _generator("34.8")
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        answer = str(problem.answer)
        if not answer.startswith("false"):
            continue
        given = problem.steps[0].content
        domain = [int(v) for v in re.search(r"D=\[([^\]]*)\]", given).group(1).split(",") if v]
        values = [int(v) for v in re.search(r"P=\[([^\]]*)\]", given).group(1).split(",") if v]
        expected = domain[values.index(0)]
        assert answer == f"false,x={expected}", (
            f"seed {seed}: not the least counterexample: {answer!r} vs x={expected}"
        )


# --------------------------------------------------------------------------
# 34.3 / 35.8: the specific bug found while adding the witness. A witness
# that is always the FIRST match under a fixed scan order can be a hidden
# function of something the question already discloses (a named variant, a
# domain size) even though the witness genuinely varies overall -- the
# per-verdict/per-answer checks above cannot see this because they never
# condition on a question field. Both stages measured a real >=50% single-
# slot shortcut before the extra field (mismatch count / poset width) was
# added; these tests pin that it stays broken.
# --------------------------------------------------------------------------

def test_no_single_question_slot_predicts_34_3():
    """Conditioned on the named variant alone, no single guess may reach 50%.

    Before the fix, `wit=<first mismatching row>` alone was correlated with
    the scan order's bias (P=Q=0 is the row `_lit`'s 40% negation rate makes
    LEAST likely to be true, so it is disproportionately the first mismatch):
    conditioned on variant=converse this scored 55.2% over 2000 draws. Adding
    `mismatches=<count>` breaks the correlation (same slice: 22-24%).

    Since ruling R-2 (2026-10-05) the name is a claim ("ψ is proposed as the
    converse of φ"), and the shared "Decide this" frame states no name, so
    those draws are skipped.
    """
    gen = _generator("34.3")
    by_variant: dict[str, Counter] = {}
    for seed in range(1200):
        problem = gen.generate(_rng=random.Random(seed))
        claim = re.search(r"proposed as the (\w+) of φ", problem.question_template)
        if claim is None:
            assert problem.question_template.startswith("Decide this"), problem.question_template
            continue
        by_variant.setdefault(claim.group(1), Counter())[str(problem.answer)] += 1
    assert len(by_variant) == 4, by_variant.keys()
    for variant, counts in by_variant.items():
        total = sum(counts.values())
        best = max(counts.values()) / total
        assert best < 0.50, (
            f"variant={variant!r}: best single guess {best:.1%} of {total} "
            f"draws -- the named variant alone predicts the full answer"
        )


def test_no_single_question_slot_predicts_35_8():
    """Conditioned on |D| alone, no single guess may reach 50% -- and, WITHIN
    the positive (`partial_order`) branch alone, no single width may either.

    Before the width-target-first construction, an unconstrained random 2D
    product order let width fall out however it fell: conditioned on |D|=4,
    `partial_order,width=2` covered 70.7% of POSITIVE draws (|D| is directly
    countable from the question's own `D=[...]` listing). Deciding the width
    uniformly over [1,|D|] before constructing the poset fixes this.

    The overall (positive+negative) per-|D| check alone is not sensitive
    enough on its own: a mutation that forces width=1 on every positive draw
    only reaches ~49% overall (positive/negative are ~50/50, so a fully
    collapsed positive half is capped near 50% of the total) and slips under
    a naive <50% gate. Conditioning on the positive branch specifically is
    what actually caught the original defect and is checked directly here.
    """
    gen = _generator("35.8")
    by_size: dict[int, Counter] = {}
    by_size_positive: dict[int, Counter] = {}
    for seed in range(2000):
        problem = gen.generate(_rng=random.Random(seed))
        dom = re.search(r"D=\[([^\]]*)\]", problem.question_template).group(1)
        size = len(dom.split(","))
        answer = str(problem.answer)
        by_size.setdefault(size, Counter())[answer] += 1
        if answer.startswith("partial_order,"):
            by_size_positive.setdefault(size, Counter())[answer] += 1
    assert set(by_size) >= {2, 3, 4}, by_size.keys()
    for size, counts in by_size.items():
        total = sum(counts.values())
        best = max(counts.values()) / total
        assert best < 0.50, (
            f"|D|={size}: best single guess {best:.1%} of {total} draws -- "
            f"the domain size alone predicts the full answer"
        )
    assert set(by_size_positive) >= {2, 3, 4}, by_size_positive.keys()
    for size, counts in by_size_positive.items():
        total = sum(counts.values())
        best = max(counts.values()) / total
        assert best < 0.60, (
            f"|D|={size} POSITIVE draws only: best single width guess "
            f"{best:.1%} of {total} draws -- width collapsed back to one "
            f"value for this domain size"
        )


def test_34_3_witness_fields_are_well_formed_and_consistent():
    """`trues`/`mismatches` are bounded, integral, and consistent with the
    verdict -- not just present."""
    gen = _generator("34.3")
    seen_trues, seen_mismatches = set(), set()
    for seed in range(600):
        problem = gen.generate(_rng=random.Random(seed))
        answer = str(problem.answer)
        if answer.startswith("equivalent,"):
            m = re.fullmatch(r"equivalent,trues=(\d)", answer)
            assert m, f"seed {seed}: malformed equivalent answer {answer!r}"
            trues = int(m.group(1))
            assert 0 <= trues <= 4, (seed, answer)
            seen_trues.add(trues)
        else:
            m = re.fullmatch(r"not_equivalent,mismatches=(\d),wit=P=([01]),Q=([01])", answer)
            assert m, f"seed {seed}: malformed not_equivalent answer {answer!r}"
            mismatches = int(m.group(1))
            assert 1 <= mismatches <= 4, (seed, answer)
            seen_mismatches.add(mismatches)
    assert len(seen_trues) >= 3, seen_trues
    assert len(seen_mismatches) >= 3, seen_mismatches


def test_35_8_width_witness_matches_an_independent_recount():
    """The width in the answer must equal an independently recomputed max
    antichain size over the SAME (domain, relation) -- not merely be present."""
    gen = _generator("35.8")
    checked = 0
    for seed in range(400):
        problem = gen.generate(_rng=random.Random(seed))
        answer = str(problem.answer)
        if not answer.startswith("partial_order,width="):
            continue
        claimed_width = int(answer.split("=", 1)[1])
        dom = re.search(r"D=\[([^\]]*)\]", problem.question_template).group(1).split(",")
        pairs = re.findall(r"\((\w+),(\w+)\)", problem.question_template)
        relset = set(pairs)

        def comparable(x, y):
            return (x, y) in relset or (y, x) in relset

        best = 1
        n = len(dom)
        for mask in range(1, 1 << n):
            elems = [dom[i] for i in range(n) if mask & (1 << i)]
            if len(elems) <= best:
                continue
            if all(not comparable(elems[i], elems[j])
                   for i in range(len(elems)) for j in range(i + 1, len(elems))):
                best = len(elems)
        assert claimed_width == best, (
            f"seed {seed}: claimed width={claimed_width} but recount gives {best}: {answer!r}"
        )
        checked += 1
    assert checked > 50, checked
