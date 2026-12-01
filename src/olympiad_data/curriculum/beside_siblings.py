"""Curriculum descriptors of the SIB-BESIDE sibling stages (bands 8, 15, 16, 23, 24-27, 32).

Pure data. ``stages.py`` adds one ``SubStageConfig`` per row, copying the
parent's domain and step budget (the sibling's trace is at most as long as the
budget allows; ``min_steps``/``max_steps`` below override the parent's where
the sibling's trace length differs). The generators are in
``generators/beside_siblings/``.

``beside_of`` is the old stage whose defective lane the sibling replaces
(maintainer ruling R1: old stages are never edited). Ids follow the orchestrator
convention: the next free decimal substage of the band, claimed in the shared
claims file first.
"""
from __future__ import annotations

from typing import NamedTuple, Optional


class BesideStage(NamedTuple):
    stage: str
    beside_of: Optional[str]
    name: str
    description: str
    min_steps: int
    max_steps: int


SIBLING_STAGES: tuple[BesideStage, ...] = (
    BesideStage("9.10", "9.4", "Right-Triangle Altitude Claim",
                "Decide whether CD=h is possible for hypotenuse segments AD, DB: h²=AD·DB", 7, 7),
    BesideStage("9.11", "9.6", "Common-Height Area Claim",
                "Decide whether two areas fit a base ratio under a common height: cross-multiply", 7, 7),
    BesideStage("9.12", "9.5", "Similarity Correspondence Claim",
                "Decide whether BC and EF fit the ratio AB/DE of a proposed similarity", 7, 7),
    BesideStage("9.13", "9.7", "30-60-90 Hypotenuse Claim and Sides",
                "Decide a hypotenuse claim from the short leg, or give (BC, AC, AB)", 6, 7),
    BesideStage("9.14", "9.3", "Isosceles Angle Claim",
                "Decide whether AB=AC fits the claimed angles at A, B, C: base angles equal and sum 180°", 7, 7),
    BesideStage("9.15", "9.1", "Triangle Angle Claim",
                "Decide whether the claimed angles at A, B, C sum to 180°", 6, 6),
    BesideStage("9.16", "9.2", "Parallel Converse Claim",
                "Decide whether l∥m from corresponding angles ∠ABC at B and ∠DCF at C", 6, 6),
    BesideStage("15.19", "15.5", "Domino Tiling of a Stated Region",
                "Colour-count obstruction or canonical scan tiling of a board with two squares removed", 10, 18),
    BesideStage("32.13", "32.11", "Span Membership Verdict",
                "Decide whether rationals s, u give s·c1+u·c2=target; det and Cramer or line test", 9, 9),
    BesideStage("8.8", "8.1", "Boundary Class with a Linear Term",
                "n≡m−1 substituted into n²+kn with a drawn k; value (1−k) mod m", 4, 5),
    BesideStage("8.9", "8.2", "Integer Solvability Verdicts",
                "Neutral solvability question for x²+y²=N, x²≡t, ax≡b, CRT pairs; both verdicts", 4, 5),
    BesideStage("8.10", "8.5", "Candidate Class Divisibility Check",
                "Does n≡c (mod m) satisfy m∣a(n−r)? via the reduced modulus m/gcd(a,m)", 5, 5),
    BesideStage("8.11", "8.7", "Euclid Parameter Primitivity Check",
                "Coprimality and parity of (m, n) decide whether Euclid's triple is primitive", 4, 4),
    BesideStage("24.16", "24.12", "Triangle Area2 Nondegeneracy",
                "area2=|det(B-A,C-A)| for a stated nondegenerate triangle ABC", 9, 9),
    BesideStage("25.16", "25.5", "Least Composite Witness",
                "Least natural n with n^2+bn+k composite, by evaluating f(0), f(1), ... in order", 5, 11),
    BesideStage("26.15", "26.14", "Smallest Prime Factor Descent",
                "Smallest prime factor of a stated composite by trial division", 5, 20),
    BesideStage("26.16", "26.11", "Integer Roots by Vieta",
                "Set of integer roots of a stated monic quadratic from the discriminant", 9, 9),
    BesideStage("27.16", "27.2", "Incidence Verdicts",
                "on_circle / foot / midpoint decided from coordinates, both verdicts drawn", 7, 10),
    BesideStage("23.13", "23.3", "CRT Systems with Drawn Congruences",
                "Three drawn congruences: pairwise gcd edges, then two progression merges or no solution", 8, 10),
    BesideStage("23.14", "23.12", "Two-Step Number Theory Compositions",
                "CRT then Euler power, LTE then 2-adic order, Pell then residues, find-all x^2=ny^2", 6, 24),
    BesideStage("23.15", "23.2", "Non-Coprime Linear Congruence Solution Sets",
                "gcd gate, normalize, invert, lift: every solution modulo m or no solution", 6, 10),
    BesideStage("16.19", "16.17", "p-adic Valuations Asked",
                "v_2(b^e-1) at every exponent parity, the odd-prime LTE verdict, v_p(v) or undefined", 6, 10),
    BesideStage("16.20", "16.13", "Square Target Solvability",
                "Is x^2 = c solvable mod m? half residue table, targets squares, non-squares and 0", 8, 8),
    BesideStage("16.21", "16.14", "Fundamental Pell Solution",
                "Continued fraction of sqrt(D) to the first convergent with p^2-Dq^2=1; square D has no solution", 8, 10),
    BesideStage("16.22", "16.11", "Factorial Mod n",
                "(n-1)! mod n: trial division, then Wilson for prime n, a factor pair for composite n", 8, 9),
    BesideStage("16.23", "16.9", "Congruence Pair Merge",
                "Merge x=a mod m1, x=b mod m2 through the gcd gate, or no solution; same-modulus pairs included", 7, 12),
    BesideStage("16.24", "16.15", "All Two-Square Pairs",
                "Every pair 0<=x<=y with x^2+y^2=n by scanning x<=sqrt(n/2), or no solution", 8, 8),
    # SIB-BESIDE-H4: proof-machinery core lanes, wide instance spaces (proof-machinery §8 B-37, DIVERSITY-1 H4).
    BesideStage("24.17", "24.1", "Core: Square Divisor Target, Wide k",
                "k|n implies k^2|n^2 with k^2 computed, k from 2 to 201", 7, 7),
    BesideStage("24.18", "24.3", "Core: Dependency Lemma, Wide k",
                "n=km gives the lemma n^2=k^2 m^2 for the target k^2|n^2, k from 2 to 201", 8, 8),
    BesideStage("24.19", "24.4", "Core: Rewrite Chain, Wide k",
                "(a+kb)^2-(a-kb)^2 expanded to 4k ab, k from 2 to 201", 8, 8),
    BesideStage("24.20", "24.5", "Core: Conjunction Split Bounds, Wide k",
                "n>=k gives n^2>=k^2 and n^3>=k^3 with the powers computed, k from 2 to 201", 9, 9),
    BesideStage("24.21", "24.7", "Core: Forall-Intro Even Powers",
                "for all integers v, v^e>=0, even e from 2 to 40, six variable names", 6, 6),
    BesideStage("25.17", "25.1", "Core: -1 Non-Residue, Every Modulus to 20",
                "(n^2+1) mod m != 0 by the square-residue table, 14 moduli m<=20", 8, 8),
    BesideStage("25.18", "25.3", "Core: Classical Non-Residue Refutation, m<=13",
                "x^2 mod m != t by contradiction, every non-residue t of every m<=13", 8, 8),
    BesideStage("25.19", "25.7", "Core: Parity Product, Odd Offsets to 399",
                "2 | n(n+c) by the mod-2 case split, odd c from 1 to 399", 8, 8),
    BesideStage("25.20", "25.9", "Core: Non-Residues mod 8 and 9, New Frames",
                "x^2 mod m != t for the 10 non-residue pairs of m in {8, 9}", 8, 8),
    BesideStage("26.17", "26.3", "Core: Scaled Odd Sum by Strong Induction, Wide c",
                "closed form of the sum of c(2i+1) over i<n, c from 1 to 200", 8, 8),
    BesideStage("26.18", "26.12", "Vieta Root Flip",
                "Flip a to the other root of a^2+b^2-kab=c; the new pair (b, a') and the measure drop", 9, 9),
    # HD-A: half-drop siblings (maintainer ruling 2026-09-27): every draw is good data, no admission predicate drops more than 10%.
    BesideStage("15.20", "15.2", "Regular Graph Handshake, Three Directions",
                "Handshake lemma v·d=2E asked for E, v or d; d>=3, so no answer equals a given", 7, 8),
    BesideStage("16.25", "16.15", "One Zero Term: Square or Not",
                "x^2+y^2=n with the zero term named: (r, 0), (0, r) or no solution, by the integer square root", 7, 7),
    BesideStage("32.14", "32.8", "Inverse or Singular, One Wording",
                "det, then adj(A)/det or singular, both outcomes under one template bank", 7, 10),
    BesideStage("25.21", "25.12", "Vieta Root Flip, Equation Stated",
                "Other root of the quadratic in the named variable of (a^2+b^2)/(ab+1)=k, and the sum drops", 9, 9),
    BesideStage("25.22", "25.14", "Euclid Witness, N Not Printed",
                "N = product of 2-4 listed primes + 1 by running products; N mod p = 1 for each p", 8, 12),
    # HD-B: half-drop siblings (maintainer ruling 2026-09-27) of proof-machinery core lanes; no admission predicate.
    BesideStage("24.22", "24.2", "Square Bound from (a-b)^2 >= 0",
                "a^2+b^2 >= 2ab at stated a, b from (a-b)^2 >= 0, both sides evaluated", 9, 9),
    BesideStage("24.23", "24.8", "Exists-Witness Value",
                "f(w) for f(n)=n^2+n+k at a stated witness w = jk or jk-1; k divides f(w), so f(n) is composite for some n", 8, 8),
    BesideStage("24.24", "24.15", "Linear Normal Form",
                "ax+b=cx+d to kx=m with k>0 and gcd(k,m)=1: collect, divide by the gcd, fix the sign", 8, 8),
    BesideStage("26.19", "26.2", "Arithmetic Sum by Weak Induction",
                "Closed form e*n^2+f*n of the sum of a+d*i over i<n, base n=1 and step k->k+1", 10, 10),
    BesideStage("26.20", "26.5", "Largest-Proper-Divisor Run",
                "Number of moves n -> n-lpd(n) from a stated start to 1, lpd(n)=n/p with p the least prime factor", 9, 19),
)
