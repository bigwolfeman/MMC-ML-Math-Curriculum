"""D-1: the affirmative lanes of 38/39/40 must SHOW work that implies the verdict.

This is a **discrimination** test, not a correctness test. Certification already
proves every one of these stages answers correctly; what it cannot see is
whether the rendered derivation supports the answer. The property asserted here
is the learnability one:

    for each affirmative lane, the check lines it renders must FAIL on the
    generator's own negative draws.

If they do not, the model has no path from the given data to the affirmative
verdict, and the cheapest way to fit the affirmative half of the stage is to
guess it from surface statistics of the instance. That is memorization
recruitment -- exactly what the SNR model says costs the WGS->SGS transition --
and on the RL side it is a directly hackable `final_answer_exactness` route.

**Measured 2026-08-01, before the repair**, by replaying each builder's own
negative-draw loop and asking how many of the non-instances it actually emits
would still pass the exact probes the affirmative lane rendered:

| lane | stages | negatives passing the affirmative probes |
|---|---|---|
| `_b_ring_hom` (1,1) probe | 39.14 | 1416/1991 = **71.1%** (Z_24->Z_4 85.1%) |
| `_b_hom` (1,2) probe | 38.13, 40.4 | 830/1670 = **49.7%** (Z_12->Z_4 61.0%) |
| `_b_axiom_audit` 3 probes | 38.2-38.6 | 697/1652 = **42.2%** |
| `_b_subgroup` closure at one element | 38.9, 40.1 | 0/1576 = 0.0% |
| `_b_ideal` `r·a mod n∈S ∀r` | 39.8, 40.8 | 0/1594 = 0.0% |

The 71.9% the 07-29 repair queue recorded for 39.14 is confirmed (71.1% here).
The bottom two rows are the honest correction to that entry: read as
mathematical claims rather than as rendered text, those two lanes were already
100% discriminating, so they were never reward-hackable the way the top three
were. They were still broken for the other reason D-1 names -- `_b_ideal`
rendered `eval: r·a mod n∈S ∀r ✓` without computing a single product and then
`check: "additive subgroup + absorption ✓"`, a constant English string, so
nothing on either line was checkable *from the question*; and `_b_subgroup`
closed with `qed: closure,identity,inverse hold`, a restatement of the
conclusion. Both now cite the theorem that makes the claim true and check a
consequence of it, following 39.6.

`test_affirmative_lane_claims_fail_on_every_negative_draw` carries the gate. It
first BINDS itself to the corpus -- every line of evidence it grades must appear
verbatim in the affirmative traces -- and only then asserts that the same
evidence fails on the negatives. Without the binding step the test would grade a
private re-implementation and keep passing over broken generators, which is the
one failure mode a discrimination gate cannot afford. Verified 2026-08-01 by
restoring the pre-repair `groups.py`/`rings.py` on disk: 58 failed / 12 passed,
with all 12 lane-stage pairs failing on the binding assertion.

`test_both_verdict_branches_open_with_the_same_disclosed_test` is the
trace-shape half of the pretraining contract: the branch point must be visible
in the trace, not decided by an unrendered O(n^2)/O(n^3) scan.

The recomputation below deliberately does NOT import the generators' helpers --
it reads `cert_payload` and recomputes, the same discipline
`certification/oracles/abstract_algebra.py` follows.
"""

from __future__ import annotations

import base64
import json
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.abstract_algebra import groups as _groups
from olympiad_data.generators.abstract_algebra import rings as _rings
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 600


def _gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def _payload(problem) -> dict:
    text = problem.cert_payload
    assert text.startswith("b64:"), text[:32]
    return json.loads(base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8"))


# --------------------------------------------------------------------------
# What each AFFIRMATIVE lane RENDERS, recomputed independently of the
# generators (from `cert_payload`, the same discipline the oracle follows).
#
# Each function returns (lines, holds):
#   lines -- the exact strings the affirmative lane emits for this instance
#   holds -- whether every verification those lines assert is actually TRUE
#
# `lines` is what binds this file to the generator. Every affirmative draw
# must contain them verbatim, so if a lane is ever weakened back to a
# spot-check the assertion below stops matching and this test fails instead
# of quietly re-passing against a stale hardcoded predicate. `holds` is then
# a statement about the work the trace really shows, not about a private
# re-implementation of it.
# --------------------------------------------------------------------------
def _set_txt(values) -> str:
    return "{" + ",".join(str(v) for v in sorted(set(values))) + "}"


def _evidence_axiom_audit(d: dict):
    """Ruling R-2 (2026-10-05, D-41): groups are shuffled cyclic tables and the Klein four-group, so the old
    `D=∅` test (T equals the addition table) no longer decides anything. The affirmative trace states the three
    failing sets of the question's check order (all empty), the inverse map, and a certificate that carries
    associativity: the powers of the least generator with `T[g^i][g^j]=g^((i+j) mod n)`, or, with no generator,
    the Klein products. Each certificate makes T a known group's table, so it holds on no negative draw."""
    n = int(d["n"])
    table = [list(map(int, row)) for row in d["table"]]
    Z = range(n)
    outside = [(a, b) for a in Z for b in Z if not 0 <= table[a][b] < n]
    ids = [x for x in Z if not outside and all(table[x][y] == y == table[y][x] for y in Z)]
    e = ids[0] if ids else 0
    noinv = [x for x in Z if not any(table[x][y] == e == table[y][x] for y in Z)] if ids else list(Z)
    pairs = "∅" if not outside else "{" + ",".join(f"({a};{b})" for a, b in outside) + "}"
    lines = [f"gate: C={{(a;b): T[a][b]∉Z_{n}}}={pairs}",
             f"gate: E={{e: T[e][x]=x=T[x][e] ∀x}}={_set_txt(ids) if ids else '∅'}"]
    if not ids or noinv or outside:
        return tuple(lines), False
    inverse = {x: next(y for y in Z if table[x][y] == e == table[y][x]) for x in Z}
    lines += [f"gate: N={{x: ∄y T[x][y]={e}=T[y][x]}}=∅",
              "eval: x⁻¹: " + ",".join(f"{x}→{inverse[x]}" for x in Z)]

    def powers(g):
        out, v = [], e
        for _ in Z:
            out.append(v)
            v = table[v][g]
        return out
    gens = [g for g in Z if len(set(powers(g))) == n]
    if gens:
        pw = powers(gens[0])
        lines += [f"eval: g={gens[0]}: (g^k)=({','.join(map(str, pw))})",
                  f"gate: T[g^i][g^j]=g^((i+j) mod {n}) ∀i,j ✓", f"use: cyclic_group: T≅Z_{n} → assoc holds"]
        holds = all(table[pw[i]][pw[j]] == pw[(i + j) % n] for i in Z for j in Z)
    else:
        if n != 4:
            return tuple(lines), False
        p, q, r = (x for x in Z if x != e)
        lines += [f"gate: T[{p}][{q}]=T[{q}][{p}]={r}, T[{p}][{r}]=T[{r}][{p}]={q}, T[{q}][{r}]=T[{r}][{q}]={p}",
                  "use: klein_four: x⁻¹=x ∀x → T≅Z_2×Z_2, assoc holds"]
        holds = (all(inverse[x] == x for x in Z) and table[p][q] == table[q][p] == r and table[p][r] == table[r][p] == q
                 and table[q][r] == table[r][q] == p)
    lines.append(f"check: C=∅, E={{{e}}}, N=∅, assoc ✓")
    return tuple(lines), holds


def _evidence_subgroup(d: dict):
    n = int(d["n"])
    H = sorted({int(x) % n for x in d["H"]})
    gen = H[1] if len(H) > 1 else 0
    cyc = sorted({(gen * k) % n for k in range(n)}) if gen else [0]
    lines = (
        f"eval: d=min(H∖{{0}})={gen}, ⟨{gen}⟩={_set_txt(cyc)}",
        f"gate: {n} mod {gen}=0 → {gen}∣{n} ✓",
        f"use: cyclic_subgroup: {gen}∣{n} → ⟨{gen}⟩≤Z_{n}",
        f"check: H=⟨{gen}⟩ ✓",
    )
    holds = bool(gen) and n % gen == 0 and set(H) == set(cyc)
    return lines, holds


def _evidence_ideal(d: dict):
    n = int(d["n"])
    S = sorted({int(x) % n for x in d["subset"]})
    gen = S[1] if len(S) > 1 else 0
    prin = sorted({(gen * k) % n for k in range(n)}) if gen else [0]
    lines = (
        f"eval: g=min(S∖{{0}})={gen}, ({gen})={_set_txt(prin)}",
        f"gate: {n} mod {gen}=0 → {gen}∣{n} ✓",
        f"use: principal_ideal: {gen}∣{n} → ({gen})⊴Z_{n}",
        f"check: S=({gen}) ✓",
    )
    holds = bool(gen) and n % gen == 0 and set(S) == set(prin)
    return lines, holds


def _evidence_reduction(theorem: str):
    """38.13/40.4 (group) and 39.14 (ring) differ only in the cited theorem."""

    def build(d: dict):
        n, cod = int(d["n"]), int(d["d"])
        m = [int(v) for v in d["map"]]
        diff = [x for x in range(n) if m[x] != x % cod]
        txt = "∅" if not diff else "{" + ";".join(str(x) for x in diff) + "}"
        lines = (
            f"gate: {n} mod {cod}=0 → {cod}∣{n} ✓",
            f"eval: D={{x: f(x)≠x mod {cod}}}={txt}",
            f"use: quotient_map: {theorem.format(d=cod, n=n)} → x↦x mod {cod}",
            f"check: D=∅ → f=x mod {cod} ✓",
        )
        holds = n % cod == 0 and not diff
        return lines, holds

    return build


# --------------------------------------------------------------------------
# Lane table
# --------------------------------------------------------------------------
class Lane:
    __slots__ = ("id", "stages", "is_negative", "evidence", "shared_lines", "builder")

    def __init__(self, id, stages, is_negative, evidence, shared_lines, builder):
        self.id = id
        self.stages = stages
        self.is_negative = is_negative
        self.evidence = evidence
        # (index, regex) the SAME disclosed test both verdict branches render
        self.shared_lines = [(i, re.compile(p)) for i, p in shared_lines]
        self.builder = builder


LANES = (
    Lane(
        id="axiom_audit",
        stages=("38.2", "38.3", "38.4", "38.5", "38.6"),
        is_negative=lambda a: a.startswith("fails:"),
        evidence=_evidence_axiom_audit,
        shared_lines=((3, r"^gate: C=\{\(a;b\): T\[a\]\[b\]∉Z_\d+\}=(∅|\{.+\})$"),),
        builder=_groups._b_axiom_audit("mix5"),
    ),
    Lane(
        id="subgroup",
        stages=("38.9", "40.1"),
        is_negative=lambda a: a.startswith("not_subgroup"),
        evidence=_evidence_subgroup,
        shared_lines=((3, r"^eval: d=min\(H∖\{0\}\)=\d+, ⟨\d+⟩=\{[\d,]+\}$"),),
        builder=_groups._b_subgroup,
    ),
    Lane(
        id="hom",
        stages=("38.13", "40.4"),
        is_negative=lambda a: a.startswith("not_homomorphism"),
        evidence=_evidence_reduction("⟨{d}⟩≤Z_{n}"),
        shared_lines=(
            (3, r"^gate: \d+ mod \d+=0 → \d+∣\d+ ✓$"),
            (4, r"^eval: D=\{x: f\(x\)≠x mod \d+\}=(∅|\{[\d;]+\})$"),
        ),
        builder=_groups._b_hom,
    ),
    Lane(
        id="ideal",
        stages=("39.8", "40.8"),
        is_negative=lambda a: a.startswith("not_ideal"),
        evidence=_evidence_ideal,
        shared_lines=((3, r"^eval: g=min\(S∖\{0\}\)=\d+, \(\d+\)=\{[\d,]+\}$"),),
        builder=_rings._b_ideal,
    ),
    Lane(
        id="ring_hom",
        stages=("39.14",),
        is_negative=lambda a: a.startswith("not_homomorphism"),
        evidence=_evidence_reduction("({d})⊴Z_{n}"),
        shared_lines=(
            (3, r"^gate: \d+ mod \d+=0 → \d+∣\d+ ✓$"),
            (4, r"^eval: D=\{x: f\(x\)≠x mod \d+\}=(∅|\{[\d;]+\})$"),
        ),
        builder=_rings._b_ring_hom,
    ),
)

LANE_STAGES = tuple((lane, stage) for lane in LANES for stage in lane.stages)
LANE_IDS = tuple(f"{lane.id}-{stage}" for lane, stage in LANE_STAGES)


def _draws(stage: str):
    gen = _gen(stage)
    return [gen.generate(_rng=random.Random(seed)) for seed in range(DRAWS)]


def _split(lane: Lane, problems):
    neg = [p for p in problems if lane.is_negative(p.answer)]
    pos = [p for p in problems if not lane.is_negative(p.answer)]
    return pos, neg


# --------------------------------------------------------------------------
# The gate
# --------------------------------------------------------------------------
@pytest.mark.parametrize("lane,stage", LANE_STAGES, ids=LANE_IDS)
def test_affirmative_lane_claims_fail_on_every_negative_draw(lane, stage):
    """The property: the shown work supports the verdict.

    Two assertions, in this order, and the order matters:

    1. **Binding.** On every affirmative draw the trace must contain the
       evidence lines `lane.evidence` renders, VERBATIM. This is what stops
       the test from grading a private re-implementation instead of the
       corpus: weaken a lane back to a spot-check and this assertion is the
       one that fires.
    2. **Discrimination.** On every negative draw, the evidence that same
       function renders must NOT hold. Pre-repair this was violated on 71.1%
       of 39.14's negatives, 49.7% of 38.13/40.4's and 42.2% of 38.2-38.6's --
       the rendered work was equally consistent with the opposite answer.
    """
    pos, neg = _split(lane, _draws(stage))
    assert len(pos) >= 30 and len(neg) >= 30, (stage, len(pos), len(neg))

    for problem in pos:
        rendered = [step.content for step in problem.steps]
        expected, holds = lane.evidence(_payload(problem))
        missing = [line for line in expected if line not in rendered]
        assert not missing, (
            f"{stage}: the affirmative trace does not render the evidence this "
            f"test grades, so the discrimination assertion below would be "
            f"checking a claim the corpus never makes.\n"
            f"  missing : {missing}\n"
            f"  rendered: " + "\n            ".join(rendered)
        )
        assert holds, (
            f"{stage}: the affirmative lane renders evidence that is FALSE on "
            f"its own positive draw -- {problem.question_template!r}"
        )

    survivors = [p for p in neg if lane.evidence(_payload(p))[1]]
    assert not survivors, (
        f"{stage}: {len(survivors)}/{len(neg)} "
        f"({100.0 * len(survivors) / len(neg):.1f}%) of this generator's own "
        f"NEGATIVE draws still satisfy everything the AFFIRMATIVE lane renders. "
        f"The affirmative verdict therefore does not follow from the shown "
        f"work, so the model must guess it. First survivor: "
        f"{survivors[0].question_template!r}"
    )


@pytest.mark.parametrize("lane,stage", LANE_STAGES, ids=LANE_IDS)
def test_both_verdict_branches_open_with_the_same_disclosed_test(lane, stage):
    """Trace-shape half of the pretraining contract.

    Choosing the affirmative vs the witness branch used to require a scan
    (O(n^3) for the Cayley audit, 576 pairs for Z_24's ring-hom test) that
    appeared nowhere in the trace -- a magic jump. Both branches must now run
    and render the same decision statistic before they split.
    """
    pos, neg = _split(lane, _draws(stage))
    for group in (pos, neg):
        for problem in group:
            lines = [step.content for step in problem.steps]
            for index, pattern in lane.shared_lines:
                assert len(lines) > index and pattern.match(lines[index]), (
                    f"{stage}: line {index} does not render the disclosed test "
                    f"{pattern.pattern!r}\n" + "\n".join(lines)
                )


# --------------------------------------------------------------------------
# D-2: `_spin` prints the instance twice
# --------------------------------------------------------------------------
_ALL_BUILDERS = tuple(
    (f"38.{i}", b) for i, b in _groups._BUILDERS.items()
) + tuple(
    (f"39.{i}", b) for i, b in _rings._BUILDERS.items()
)


@pytest.mark.parametrize("stage,builder", _ALL_BUILDERS, ids=[s for s, _ in _ALL_BUILDERS])
def test_q_core_never_restates_the_instance_surface(stage, builder):
    """D-2: `_spin` composes `q_core` + `surface`, so any instance value a
    builder puts in BOTH halves is printed twice in the visible question.

    Measured 2026-08-01 over 400 draws x 46 stages (bands 38/39/40): a repeated
    token block appeared in 100% of draws on every stage, mean 9.4 of 47.6
    question tokens (19.8%); 39.14 was worst at 32.1 mean / 49 max out of 101.
    After making every `q_core` in these two files data-free: mean question
    47.6 -> 37.7 tokens, duplicated block 9.4 -> 2.4 (6.3%), and 39.14's
    question 101.0 -> 60.1. Question tokens compete with the derivation for the
    512 ceiling, and truncation is right-side, so the `<|A|>` block is what an
    overrun costs.

    The invariant: `q_core` states the TASK, `surface` states the INSTANCE, so
    no digit run may appear in both. (38.12's `q_core` legitimately names the
    fixed ambient group `S_3`; its surface holds 3-permutations over {0,1,2},
    so the sets stay disjoint.)
    """
    rng = random.Random(20260801)
    for _ in range(200):
        q_core, surface, _ans, _data, _steps = builder("standard", rng)
        shared = set(re.findall(r"\d+", q_core)) & set(re.findall(r"\d+", surface))
        assert not shared, (
            f"{stage}: q_core and surface both state {sorted(shared)}, so "
            f"_spin prints it twice.\n  q_core : {q_core}\n  surface: {surface}"
        )
