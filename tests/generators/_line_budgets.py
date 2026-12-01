"""Per-stage trace line budgets for the new-grammar domain generators.

Two test modules assert this same cap -- `test_stage31_34_35_domain_generators`
and `test_stage32_33_36_37_domain_generators` -- and they had drifted into two
hand-maintained elif chains with the same comments copy-pasted between them. A
cap raised in one and not the other fails a build for a reason that has nothing
to do with the stage being edited, so the table lives here once.

Compute lanes get 10 lines. Every entry below buys extra lines to DERIVE a value
the trace previously produced from nowhere -- the extra lines ARE the fix, so the
cap moves rather than the trace. The binding budget is sequence length, and it is
not close: the longest of the 2026-07-25 rebuilds tokenizes to 462 against the
512-token training ceiling (measured over 500 draws per stage with the 17
special tokens registered).
"""
from __future__ import annotations

DEFAULT_LINE_BUDGET = 10

# Keyed by stage id. `line_budget()` also accepts a registry name, which ends in
# the stage id with dots replaced by underscores (`stage32_inverse_32_8`).
LINE_BUDGETS: dict[str, int] = {
    # --- band 32 -----------------------------------------------------------
    # Cramer split: per-variable numerator determinant, then the division.
    "32.5": 11,
    # Multiplier, elimination, pivot normalization and (at full rank) clearing
    # the entry above the second pivot, each as its own step. The whole
    # reduction used to be one asserted `eval: rref=[[...]]`.
    "32.6": 12,
    # 3x3 cofactor lane fully decomposed (3 minors, 3 signed cofactor products,
    # a 2-step running sum) so the model never fuses 3 products and a 3-term sum
    # into one magic-jump line -- it mis-added −120 for −130.
    "32.7": 13,
    # The adjugate swap and both sign flips, one division per entry, and a check
    # that multiplies out both diagonal entries of A·A⁻¹ so all four entries of
    # the answer are covered. The old single `rw:` hid every bit of that.
    "32.8": 13,
    # Three 2x2 minors decide the rank, then a witness for the nullity: a null
    # vector at rank 2, the row multiplier at rank 1, A itself at rank 0.
    "32.9": 12,
    # The dependent+in-span lane derives the multiplier AND declares the
    # convention that fixes the otherwise non-unique second coefficient.
    "32.11": 11,
    "32.12": 11,
    # --- band 33 -----------------------------------------------------------
    # Numerator determinant and quotient split apart, per coordinate.
    "33.3": 11,
    # Discriminant, root, and one quadratic-formula step per eigenvalue,
    # replacing `(λ−−2)(λ−6)=0` handed over by factorisation fiat.
    "33.4": 12,
    # Both matrix products written out entry by entry, and det(P) computed
    # rather than asserted inside the gate that depends on it.
    "33.6": 12,
    "33.7": 11,
    "33.8": 11,
    # Both leaves computed before they are claimed: trace, determinant,
    # discriminant, and one step per eigenvalue.
    "33.12": 15,
    "33.14": 12,
    # Form A−λI, solve the row that produced v, reduce to primitive, norm, root,
    # normalize, verify Av=λv. The old 10-line version fit only by making v
    # appear ready-made and by printing `4²+−3²=25`, which parses as 7.
    "33.15": 11,
    # --- bands 36/37 -------------------------------------------------------
    # 37.5 derives all THREE distinct covariance entries; 37.7 derives slope AND
    # intercept. Both used to fit in 10 lines only by emitting values no line
    # computed -- Cov[1][1] first appeared inside the answer.
    "37.5": 12,
    # 37.7 went to 13 on 2026-07-28. The intercept was `c=(Σy−m·Σx)/n`: one
    # line fusing fraction x integer, common denominator, subtract, divide by n
    # and reduce, and the stage's only fraction arithmetic. On the live run
    # every wrong holdout sample had a correct slope and an intercept that
    # failed inside it, with the generation probe landing on that numerator's
    # first digit at p=0.83. Cramer's rule splits it into `cnum=Σy·Σx²−Σx·Σxy`
    # and `c=cnum/den`, so num/cnum/den all share one `a·b−c·d` shape and every
    # intermediate is an integer. Worst case measured 461/512 tokens over 1500
    # draws through the real spin+format path (was 457).
    "37.7": 13,
    # Genuine multi-leaf assemblies.
    "31.15": 11,
    "34.12": 11,
    "35.13": 11,
    "36.13": 11,
    "37.12": 11,
    "38.18": 11,
    "39.16": 11,
    "40.12": 11,
    # --- band 38 -----------------------------------------------------------
    # 2026-10-05 (ruling R-2, D-41). The axiom audit states each axiom's failing
    # set in the question's order (closure C, identity E, no-inverse N), so the
    # reported axiom and its least witness are read off a shown set. A group
    # draw then lists the inverse map and a certificate that carries
    # associativity (the least generator's powers and T[g^i][g^j]=g^(i+j), or
    # the Klein products); an associativity failure lists the inverse map and
    # both sides at the least triple. The old trace compared T with the
    # addition table of Z_n, which decided only because every group draw was
    # that table, and its inverse branch wrote `0∉ row x` for a row that held 0.
    "38.2": 12,
    "38.3": 12,
    "38.4": 12,
    "38.5": 12,
    "38.6": 12,
    # --- band 39 -----------------------------------------------------------
    # 2026-09-01. Long division streamed one quotient coefficient per step:
    # inverse of lead(g) once, then `eval:` + `sub:` per degree of f down to
    # deg g (up to 3 pairs), two `rw:` lines, the q·g expansion, check, gate.
    # The old 8-line trace printed the whole quotient low-endian on one line,
    # which put the last-computed coefficient first. Mirrors
    # `rings._POLY_DIV_LINE_BUDGET`.
    "39.11": 17,
}


def line_budget(stage_or_name: str) -> int:
    """Cap for a stage id (`33.6`) or a registry name (`stage33_..._33_6`)."""
    if stage_or_name in LINE_BUDGETS:
        return LINE_BUDGETS[stage_or_name]
    for stage, limit in LINE_BUDGETS.items():
        if stage_or_name.endswith(stage.replace(".", "_")):
            return limit
    return DEFAULT_LINE_BUDGET
