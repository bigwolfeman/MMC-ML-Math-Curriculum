"""Cluster c4 (stages 81-84) derivation renderers: the trace must reach the answer.

Two independent things are gated here.

1. **Independent recompute.** For each stage below the expected answer is
   recomputed from the certified payload by an implementation that does NOT
   share code with the generator (brute force where the generator used a closed
   form, and vice versa), then compared with ``problem.answer``. A mismatch is
   either a generator bug or a bug in this file -- both need a human.

2. **The derivation reaches that answer.** The value the rendered lines end on
   is parsed back out of the trace and compared with the answer. This is what
   stops a renderer from drifting: lines that "look like work" but land on a
   different number fail here. Stages 71-84 previously emitted a byte-identical
   body with the answer as an unexplained jump; a renderer that silently stopped
   deriving would pass every structural check but fail this one.
"""
from __future__ import annotations

import itertools
import math
import random
import re
from fractions import Fraction

import pytest

import olympiad_data.generators  # noqa: F401  registers every cluster
import olympiad_data.generators.verified_goal_breadth as breadth
from olympiad_data.certification.oracles.verified_goal import _decode_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_steps import MINUS

DRAWS = 220
# Largest colouring space `test_burnside_answer_and_derivation` will enumerate.
# 83.5's pool reaches k**n = 10**7, which no test should walk; the assertion at
# the end of that test is what stops the cap from hollowing it out.
_BRUTE_FORCE_COLOURINGS = 20_000
_DERIVATION_KINDS = {"eval", "gate", "fact", "rw", "wit", "gap"}
_C4_STAGES = tuple(
    spec.stage for root in (81, 82, 83, 84) for spec in breadth._specs_for_root(root)
)


def _generate(stage: str, seed: int):
    spec = next(
        spec
        for root in (81, 82, 83, 84)
        for spec in breadth._specs_for_root(root)
        if spec.stage == stage
    )
    gen = GeneratorRegistry.get(spec.registry)
    return gen.generate(_rng=random.Random(seed))


def _checks(problem) -> list[dict]:
    payload = _decode_payload(problem.cert_payload)
    return list(payload["checks"])


def _body(problem) -> list[str]:
    return [
        step.content
        for step in problem.steps
        if step.content.partition(":")[0] in _DERIVATION_KINDS
    ]


def _plain(text: str) -> str:
    """Trace text back to ASCII arithmetic for parsing."""
    return text.replace(MINUS, "-")


def _find(lines, pattern: str) -> str | None:
    for line in lines:
        match = re.search(pattern, _plain(line))
        if match:
            return match.group(1)
    return None


def _rat(value) -> Fraction:
    return Fraction(value[0], value[1]) if isinstance(value, list) else Fraction(value)


# ---------------------------------------------------------------------------
# 83.2 / 83.7 -- exact least squares (normal_equations_2x2)
# ---------------------------------------------------------------------------


def _ols_by_elimination(rows, ys):
    """Solve the normal equations by Gaussian elimination (the generator uses a
    closed-form determinant expression; this route shares no code with it)."""
    a11 = sum(r[0] * r[0] for r in rows)
    a12 = sum(r[0] * r[1] for r in rows)
    a22 = sum(r[1] * r[1] for r in rows)
    b1 = sum(r[0] * y for r, y in zip(rows, ys))
    b2 = sum(r[1] * y for r, y in zip(rows, ys))
    if a11 == 0:
        return None
    factor = Fraction(a12, a11)
    pivot = a22 - factor * a12
    if pivot == 0:
        return None
    beta1 = (b2 - factor * b1) / pivot
    beta0 = (Fraction(b1) - a12 * beta1) / a11
    return beta0, beta1


def _fstr(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


@pytest.mark.parametrize("stage", ["83.2", "83.7"])
def test_least_squares_answer_and_derivation(stage):
    seen_unique = 0
    for seed in range(DRAWS):
        problem = _generate(stage, seed)
        check = next(c for c in _checks(problem) if c["op"] == "normal_equations_2x2")
        rows = [[Fraction(v) for v in row] for row in check["A"]]
        ys = [Fraction(v) for v in check["y"]]
        solved = _ols_by_elimination(rows, ys)
        if solved is None:
            assert problem.answer == "no_unique_solution", (stage, seed, problem.answer)
            continue
        seen_unique += 1
        beta0, beta1 = solved
        assert problem.answer == f"beta=({_fstr(beta0)},{_fstr(beta1)})", (stage, seed)
        lines = _body(problem)
        got0 = _find(lines, r"β₀=.*=(-?\d+(?:/\d+)?)$")
        got1 = _find(lines, r"β₁=.*=(-?\d+(?:/\d+)?)$")
        assert got0 is not None and got1 is not None, (stage, seed, lines)
        assert Fraction(got0) == beta0 and Fraction(got1) == beta1, (stage, seed, lines)
    assert seen_unique > 0


# ---------------------------------------------------------------------------
# 83.1 -- covariance spectrum (cov_matrix_psd + eig_2x2_rational)
# ---------------------------------------------------------------------------


def _isqrt_exact(value: Fraction) -> Fraction | None:
    n_root = math.isqrt(value.numerator)
    d_root = math.isqrt(value.denominator)
    if n_root * n_root != value.numerator or d_root * d_root != value.denominator:
        return None
    return Fraction(n_root, d_root)


def test_eig_answer_and_derivation():
    for seed in range(DRAWS):
        problem = _generate("83.1", seed)
        checks = _checks(problem)
        cov = next(c for c in checks if c["op"] == "cov_matrix_psd")
        # Independent covariance: raw moments over the support, no shared code.
        support = [[_rat(v) for v in point] for point in cov["support"]]
        probs = [_rat(p) for p in cov["probs"]]
        mean = [sum(p * pt[j] for p, pt in zip(probs, support)) for j in range(2)]
        sigma = [
            [
                sum(p * pt[j] * pt[k] for p, pt in zip(probs, support)) - mean[j] * mean[k]
                for k in range(2)
            ]
            for j in range(2)
        ]
        trace = sigma[0][0] + sigma[1][1]
        det = sigma[0][0] * sigma[1][1] - sigma[0][1] * sigma[1][0]
        root = _isqrt_exact(trace * trace - 4 * det)
        assert root is not None, (seed, sigma)
        roots = {(trace + root) / 2, (trace - root) / 2}
        answer_values = {Fraction(v) for v in problem.answer.removeprefix("eigs=").split(",")}
        assert answer_values == roots, (seed, problem.answer, roots)
        lines = _body(problem)
        # 2026-09-05: the λ line is a chain; the LAST link is the root pair.
        derived = _find(lines, r"λ=.*=(-?\d+(?:/\d+)?,-?\d+(?:/\d+)?)$")
        assert derived is not None, (seed, lines)
        assert {Fraction(v) for v in derived.split(",")} == roots, (seed, lines)


# ---------------------------------------------------------------------------
# 84.5 -- complete residue case analysis (exhaustive_residue_cases)
# ---------------------------------------------------------------------------


def test_residue_cases_answer_and_derivation():
    powers = {"square": 2, "cube": 3, "fourth_power": 4}
    hits = misses = 0
    for seed in range(DRAWS):
        problem = _generate("84.5", seed)
        check = next(c for c in _checks(problem) if c["op"] == "exhaustive_residue_cases")
        modulus = check["modulus"]
        power = powers[check["expr"]]
        # Brute force over the residues rather than trusting `values`.
        image = {pow(r, power, modulus) for r in range(modulus)}
        expected = "attained" if check["target"] in image else "no_solution"
        assert problem.answer == expected, (seed, problem.answer, sorted(image))
        lines = _body(problem)
        if expected == "attained":
            hits += 1
            witness = _find(lines, r"^wit: (\d+)")
            assert witness is not None, (seed, lines)
            assert pow(int(witness), power, modulus) == check["target"], (seed, lines)
        else:
            misses += 1
            gate = _find(lines, r"^gate: (\d+)∉")
            assert gate is not None and int(gate) == check["target"], (seed, lines)
        # every residue class is replayed, exactly once
        replayed = [line for line in lines if re.match(r"^eval: \d+[⁰¹²³⁴]", line)]
        assert len(replayed) == modulus, (seed, len(replayed), modulus)
    assert hits and misses


# ---------------------------------------------------------------------------
# Remaining stages: independent answer recompute + the value the trace lands on
# ---------------------------------------------------------------------------


def test_crt_residue_answer_and_derivation():
    for seed in range(DRAWS):
        problem = _generate("83.3", seed)
        checks = _checks(problem)
        combined = checks[-1]
        value, modulus = combined["value"], combined["modulus"]
        # Independent: search the residue class directly instead of using %.
        residue = next(r for r in range(modulus) if (value - r) % modulus == 0)
        assert problem.answer == f"x={residue} mod {modulus}", (seed, problem.answer)
        assert any(
            _plain(line) == f"eval: {value}={value // modulus}·{modulus}+{residue}"
            for line in _body(problem)
        ), (seed, _body(problem))


def _burnside_permutations(beads: int, label: str) -> list[tuple[int, ...]]:
    """The group 83.5's question names, as explicit position permutations.

    Rebuilt from the SURFACE text rather than from the payload, so nothing the
    generator computed is trusted. Rotation by j sends position i to i+j; the
    reflection through r sends i to r-i.
    """
    rotations = [tuple((i + j) % beads for i in range(beads)) for j in range(beads)]
    if label == "rotation":
        return rotations
    if label == "rotation+reflection":
        return rotations + [
            tuple((r - i) % beads for i in range(beads)) for r in range(beads)
        ]
    match = re.fullmatch(r"rotation by (\d+) \(order (\d+)\)", label)
    assert match, f"unparsed 83.5 group {label!r}"
    step, order = int(match.group(1)), int(match.group(2))
    assert step * order == beads
    return [tuple((i + j * step) % beads for i in range(beads)) for j in range(order)]


def test_burnside_answer_and_derivation():
    """D-12 (2026-08-01): generalised with the 83.5 instance space.

    This used to enumerate 2-colourings under the full rotation group, which was
    83.5's ENTIRE space (four problems, the worst generator in the corpus). The
    stage now draws the colour count, the bead count and the group, so the
    independent check enumerates colourings of the stated group instead -- still
    a brute-force orbit count against the generator's closed form, and still
    reading nothing but the surface.

    Colouring spaces above `_BRUTE_FORCE_COLOURINGS` are skipped (k**n reaches
    10**7 in the widened pool), so the loop below asserts the branch actually
    ran on a useful share of draws rather than quietly becoming vacuous.
    """
    brute_forced = 0
    for seed in range(DRAWS):
        problem = _generate("83.5", seed)
        surface = _decode_payload(problem.cert_payload)["surface"]
        match = re.fullmatch(
            r"(\d+)-color necklaces on (\d+) beads under (.+), fixed=\[.*\]", surface)
        assert match, (seed, surface)
        colours, beads, label = int(match.group(1)), int(match.group(2)), match.group(3)
        permutations = _burnside_permutations(beads, label)
        check = next(c for c in _checks(problem) if c["op"] == "burnside")
        assert check["group_order"] == len(permutations), (seed, surface)
        if colours**beads <= _BRUTE_FORCE_COLOURINGS:
            brute_forced += 1
            seen, orbits = set(), 0
            for colouring in itertools.product(range(colours), repeat=beads):
                if colouring in seen:
                    continue
                orbits += 1
                for permutation in permutations:
                    seen.add(tuple(colouring[permutation[i]] for i in range(beads)))
            assert problem.answer == f"orbits={orbits}", (seed, problem.answer, orbits)
            assert _find(_body(problem), r"\|X/G\|=.*=(\d+)$") == str(orbits), seed
    assert brute_forced >= DRAWS // 8, (
        f"only {brute_forced} of {DRAWS} draws were small enough to orbit-count "
        f"by brute force; this test has gone nearly vacuous. Either raise "
        f"_BRUTE_FORCE_COLOURINGS or narrow 83.5's colour/bead bounds."
    )


def test_modular_inverse_answer_and_derivation():
    for seed in range(DRAWS):
        problem = _generate("84.6", seed)
        check = next(c for c in _checks(problem) if c["op"] == "ext_euclid_witness")
        a, m = check["a"], check["m"]
        # Independent: exhaustive search for the inverse instead of pow(a, -1, m).
        inverse = next(j for j in range(m) if (a * j) % m == 1)
        assert problem.answer == f"inv={inverse}", (seed, problem.answer, inverse)
        gate = _find(_body(problem), rf"^gate: {a}·(\d+)≡1")
        assert gate is not None and int(gate) == inverse, (seed, _body(problem))


def test_ball_membership_answer_and_derivation():
    kinds = set()
    for seed in range(DRAWS):
        problem = _generate("81.2", seed)
        check = next(c for c in _checks(problem) if c["op"] == "ball_membership")
        kinds.add(check["kind"])
        radius = _rat(check["radius"])
        strict = bool(check["open"])
        if check["kind"] == "real_line":
            center = _rat(check["center"])
            inside = sum(
                1
                for row in check["points"]
                if (abs(_rat(row[0]) - center) < radius if strict
                    else abs(_rat(row[0]) - center) <= radius)
            )
            assert problem.answer == f"inside={inside}/{len(check['points'])}", seed
            assert _find(_body(problem), r"\|B∩P\|/\|P\|=(\d+)/") == str(inside), seed
        else:
            dist = {frozenset((row[0], row[1])): _rat(row[2]) for row in check["d"]}
            center = check["center"]
            members = [
                p
                for p in check["points"]
                if (Fraction(0) if p == center else dist[frozenset((center, p))])
                < radius
                or (
                    not strict
                    and (Fraction(0) if p == center else dist[frozenset((center, p))])
                    == radius
                )
            ]
            assert problem.answer == f"|B|={len(members)}", seed
            assert _find(_body(problem), r"\|B\|=(\d+)$") == str(len(members)), seed
    assert kinds == {"real_line", "finite"}


def test_metric_verdict_matches_brute_force_triangle_check():
    verdicts = set()
    for seed in range(DRAWS):
        problem = _generate("81.1", seed)
        check = next(c for c in _checks(problem) if c["op"] == "metric_axioms_table")
        points = check["points"]
        dist = {frozenset((row[0], row[1])): _rat(row[2]) for row in check["d"]}

        def d(i, j):
            return Fraction(0) if i == j else dist[frozenset((i, j))]

        # Independent: all ordered triples, the way the oracle quantifies it --
        # the renderer only gates the largest side of each unordered triple.
        ok = all(v > 0 for v in dist.values()) and all(
            d(i, k) <= d(i, j) + d(j, k) for i in points for j in points for k in points
        )
        assert problem.answer == ("metric" if ok else "not_metric"), seed
        verdicts.add(problem.answer)
        # A violated triple must surface as a '>' gate; a metric must have none.
        violated = [
            line
            for line in _body(problem)
            if line.startswith("gate: d(") and ">" in line
        ]
        assert bool(violated) is (not ok), (seed, _body(problem))
    assert verdicts == {"metric", "not_metric"}


def test_bounded_square_min_and_circle_answers():
    for seed in range(DRAWS):
        problem = _generate("83.4", seed)
        check = next(c for c in _checks(problem) if c["op"] == "bounded_square_min")
        minimum = min(x * x for x in range(check["lo"], check["hi"] + 1))
        assert problem.answer == f"min={minimum}", seed
        assert _find(_body(problem), r"\\min.*x²=.*=(\d+)$") == str(minimum), seed

        problem = _generate("83.6", seed)
        check = next(c for c in _checks(problem) if c["op"] == "dot_zero")
        a, b = check["u"]
        assert problem.answer == f"|iz|^2={a * a + b * b}", seed
        assert any("⊥" in line for line in _body(problem)), seed


def _bfs_layer_count(edges, start) -> int:
    """Independent BFS (does not reuse the generator's ``_bfs`` helper): the
    number of frontiers reached from ``start`` over the undirected graph."""
    adjacency: dict[int, set[int]] = {}
    for u, v in edges:
        adjacency.setdefault(u, set()).add(v)
        adjacency.setdefault(v, set()).add(u)
    adjacency.setdefault(start, set())
    frontier = {start}
    visited = {start}
    layers = 1
    while True:
        nxt = {w for u in frontier for w in adjacency.get(u, ())} - visited
        if not nxt:
            return layers
        visited |= nxt
        frontier = nxt
        layers += 1


def test_tree_and_induction_answers():
    for seed in range(DRAWS):
        problem = _generate("84.10", seed)
        check = next(c for c in _checks(problem) if c["op"] == "tree_edges")
        bfs_check = next(c for c in _checks(problem) if c["op"] == "bfs_frontiers")
        # 2026-07-26: answer changed from f"tree_n={n}_e={n-1}" (both values
        # already stated verbatim in the surface, a shallow readout) to the
        # genuine BFS layer count, mirroring sibling 84.1.
        layers = _bfs_layer_count(bfs_check["edges"], bfs_check["start"])
        assert problem.answer == f"layers={layers}", seed
        assert _find(_body(problem), r"^gate: \|E\|=(\d+)=") == str(check["edges"]), seed

        problem = _generate("84.4", seed)
        check = next(c for c in _checks(problem) if c["op"] == "induction_certificate")
        # Independent: sum the terms one by one; the generator used closed forms.
        family = check["statement_family"]
        for n, declared in check["instances"]:
            if family == "sum_odd_square":
                total = sum(Fraction(2 * k - 1) for k in range(1, n + 1))
            elif family == "sum_first_n":
                total = sum(Fraction(k) for k in range(1, n + 1))
            elif family == "sum_squares":
                total = sum(Fraction(k * k) for k in range(1, n + 1))
            else:
                ratio = _rat(check["r"])
                total = sum((ratio ** k for k in range(n + 1)), Fraction(0))
            assert total == _rat(declared), (seed, family, n)
            rendered = _find(_body(problem), rf"^eval: C\({n}\)=.*=(-?\d+(?:/\d+)?)$")
            assert rendered is not None and Fraction(rendered) == total, (seed, family, n)


# ---------------------------------------------------------------------------
# Trace-shape regressions
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("stage", _C4_STAGES)
def test_every_c4_stage_derives_and_varies(stage):
    bodies = set()
    for seed in range(24):
        problem = _generate(stage, seed)
        body = _body(problem)
        assert body, f"{stage}: empty derivation body (magic jump)"
        for line in body:
            assert "-" not in line.partition(":")[2], f"{stage}: ASCII hyphen in {line!r}"
            assert "{{" not in line and "}}" not in line, f"{stage}: brace marker {line!r}"
        bodies.add(tuple(body))
    assert len(bodies) > 1, f"{stage}: constant derivation body across seeds"


def test_84_3_answer_split_not_skewed_by_identity_permutation():
    """holds/violated must stay near 50/50 -- guards the identity-permutation
    retry-escape bug.

    84.3 flips a fair `want_violated` coin, then (when True) resamples until
    f,g genuinely don't commute. The old retry only resampled `g_perm`,
    holding `f_perm` fixed; whenever `f_perm` happened to draw the IDENTITY
    permutation (every g commutes with it), the retry loop could never
    escape and silently fell through with a commuting pair despite
    `want_violated=True`, flipping the answer to "holds". At n=4 that draw
    was 1/24; forcing n=3 for the token-budget fix (verified_goal_breadth_c4)
    made it 1/6 and skewed the observed split to ~59/41 in simulation. The
    fix resamples both `f_perm` and `g_perm` on retry. This test checks the
    OBSERVABLE split stays close to fair rather than asserting the internal
    retry mechanics, so it would catch any equivalent regression, not just
    this exact bug.
    """
    counts = {"inverse_reversal_holds": 0, "inverse_reversal_violated": 0}
    for seed in range(800):
        problem = _generate("84.3", seed)
        counts[problem.answer] += 1
    total = sum(counts.values())
    assert total == 800
    holds_frac = counts["inverse_reversal_holds"] / total
    # A fair coin over 800 draws has a ~1.8pp standard deviation (measured:
    # the fixed generator lands at ~49.6/50.4). The bug reliably produces a
    # ~59/41 split over the same 800 seeds -- about 5 sigma out. 44/56 is a
    # ~2.3-sigma margin around fair: wide enough not to be flaky against
    # ordinary sampling noise, tight enough that the buggy split (measured at
    # both large-N simulation and these exact 800 seeds) reliably fails it.
    assert 0.44 <= holds_frac <= 0.56, (counts, holds_frac)


@pytest.mark.parametrize("stage", _C4_STAGES)
def test_c4_derivation_length_stays_within_the_measured_budget(stage):
    """Character proxy for the 512-token right-truncation ceiling.

    Training truncates from the right, so an overlong trace loses its answer
    region. The token gate itself lives in the cluster report (it needs the
    StarCoder2 tokenizer); this keeps the *shape* from regressing further:
    ~2.6 chars/token measured on this corpus, and no stage may add steps beyond
    the formatter's hard ``MAX_STEPS`` either.
    """
    for seed in range(24):
        problem = _generate(stage, seed)
        assert len(problem.steps) <= 40, (stage, seed, len(problem.steps))
        derivation_chars = sum(len(line) for line in _body(problem))
        assert derivation_chars <= 1200, (stage, seed, derivation_chars)
