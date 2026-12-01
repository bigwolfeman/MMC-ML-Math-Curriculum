"""Curriculum descriptors of the 71-84 sibling stages (grounded-question siblings).

Pure data. ``stages.py`` adds one ``SubStageConfig`` per row, copying the
parent's domain and step budget; ``verified_goal_breadth._specs_for_root``
skips these ids so the old breadth builder never registers a generator for
them (it would dispatch the id to a wrong branch); the generators are in
``generators/verified_goal_siblings.py``.

``beside_of`` is the old stage whose certified instance the sibling reuses
(``None`` for new material). A sibling with a new instance design still names
the old stage it replaces. Ids follow the orchestrator convention: the next
free decimal substage of the band, claimed in the shared claims file first.
"""
from __future__ import annotations

from typing import NamedTuple, Optional


class SiblingStage(NamedTuple):
    stage: str
    beside_of: Optional[str]
    name: str
    description: str


# Band 71 (SIB-71; G9 verified-goal-71.md §8 B-1..B-16).
_BAND_71 = (
    SiblingStage("71.11", "71.1", "Monotone Bounded Sequences",
                 "Closed-form a_n=(un+v)/(rn+w): monotone verdict plus inf and sup"),
    SiblingStage("71.12", "71.2", "Least N Limit Witness",
                 "Least N with |a_n-L|<1/m for a_n=(pn+q)/(rn+s)"),
    SiblingStage("71.13", "71.3", "Least N Squeeze Witness",
                 "Least N with c/n<1/m from |a_n|<=c/n"),
    SiblingStage("71.14", "71.4", "Subsequence Limits Decide Convergence",
                 "Even/odd subsequential limits: limit L or the gap"),
    SiblingStage("71.15", "71.5", "Least N Cauchy Tail",
                 "Least N with c/(N+1)<1/m"),
    SiblingStage("71.16", "71.6", "Tail-Window Sup and Inf",
                 "sup and inf of a_n=(-1)^n(u+v/n) over n>=N"),
    SiblingStage("71.17", "71.7", "Series Gate Asked",
                 "Geometric sum or |r|-1; p-series verdict and p-1"),
    SiblingStage("71.18", "71.8", "Alternating Series Bound Asked",
                 "First omitted term bounds |S-S_N| for c_n=1/(an+b)"),
    SiblingStage("71.19", "71.9", "Radius From an Even-Power Series",
                 "Radius of sum (x-c)^(2n)/w_n with w_n over R^2"),
    SiblingStage("71.20", "71.10", "Telescoping Partial Sum Asked",
                 "S_N of sum 1/(n(n+1))"),
)


# Band 74-76 (SIB-71; M71 traces/QUESTIONS-71-84.md band74-76 rows; c2 builders).
_BAND_74 = (
    SiblingStage("74.11", "74.1", "Induction Recurrence Term Asked",
                 "x_(n+1)=a*x_n+b, x0 given: x_n not named"),
    SiblingStage("74.12", "74.2", "Reachable Count Asked",
                 "BFS/DFS reachable-vertex count never asked"),
    SiblingStage("74.13", "74.3", "Topological Order Asked",
                 "Lexicographically-smallest order or cycle, tie-break disclosed"),
    SiblingStage("74.14", "74.4", "Shortest-Path Target Asked",
                 "Distance to the greatest-index vertex, target convention disclosed"),
    SiblingStage("74.15", "74.5", "MST Weight Asked",
                 "Minimum spanning tree total weight never asked"),
    SiblingStage("74.16", "74.6", "Edit Distance Asked",
                 "Minimum edit-distance operation count never asked"),
    SiblingStage("74.17", "74.7", "DP Optimum Asked",
                 "Coin/knapsack/grid/lcs optimum named; coin_min infeasible branch disclosed"),
    SiblingStage("74.18", "74.8", "Characteristic Recurrence Term Asked",
                 "x_(n+2)=c1*x_(n+1)+c2*x_n: x2 not named"),
    SiblingStage("74.19", "74.9", "Big-O Witness Asked",
                 "(c,n0) witness convention and the not_O branch disclosed"),
    SiblingStage("74.20", "74.10", "Algorithmic Assembly Target Asked",
                 "Topo order plus shortest-path target, target convention disclosed"),
)

# Band 75 (SIB-71; c2 builder, automata/languages/boolean structure).
_BAND_75 = (
    SiblingStage("75.9", "75.1", "DFA Run Outcome Asked",
                 "accept/reject/stuck never asked, stuck index disclosed"),
    SiblingStage("75.10", "75.2", "NFA Reachable-Subset Count Asked",
                 "Subset-construction reachable count, empty-subset convention disclosed"),
    SiblingStage("75.11", "75.3", "Regex-Lite Acceptance Asked",
                 "Closed pattern family named; acceptance never asked"),
    SiblingStage("75.12", "75.4", "Grammar Derivability Asked",
                 "a^k b^k derivability; full rejection-reason taxonomy disclosed"),
    SiblingStage("75.13", "75.5", "Boolean Circuit Output Asked",
                 "Netlist output bit never asked"),
    SiblingStage("75.14", "75.6", "CNF Verdict Asked",
                 "satisfied/falsified or sat/unsat never asked"),
    SiblingStage("75.15", "75.7", "Resolvent Width Asked",
                 "Question named the resolvent itself (MISLEADING); width is the certified answer"),
    SiblingStage("75.16", "75.8", "DFA-Circuit Assembly Bit Asked",
                 "Final gate output bit never asked"),
)

# Band 76 (SIB-71; c2 builder, ODE/dynamics lite).
_BAND_76 = (
    SiblingStage("76.9", "76.1", "Separable ODE Slope Asked",
                 "y=C*e^p(x), p(x0)=0: y prime(x0) never asked"),
    SiblingStage("76.10", "76.2", "Linear ODE Initial Value Asked",
                 "y'+by=r(x): y(x0) never asked"),
    SiblingStage("76.11", "76.3", "Recurrence Fixed Point Asked",
                 "x_(n+1)=alpha*x_n+beta: fixed point never asked"),
    SiblingStage("76.12", "76.4", "Stability Classes and System Verdict Asked",
                 "Equilibrium classes and asymptotic-stability verdict never asked"),
    SiblingStage("76.13", "76.5", "Phase-Line Class List Asked",
                 "Equilibrium stability class list never asked"),
    SiblingStage("76.14", "76.6", "Matrix Recurrence State Asked",
                 "x_t vector never asked"),
    SiblingStage("76.15", "76.7", "Logistic Constant Asked",
                 "Closed form disclosed; C from the initial condition never asked"),
    SiblingStage("76.16", "76.8", "Dynamical Assembly Asked",
                 "Map fixed point and flow class list never asked"),
)

# Band 72 (SIB-71-W72; M71 traces/QUESTIONS-71-84.md band72 rows; c1 builders).
_BAND_72 = (
    SiblingStage("72.11", "72.1", "Linear Epsilon-Delta Witness Asked",
                 "Tight delta for the linear branch of an eps-delta witness pair"),
    SiblingStage("72.12", "72.2", "Continuity Classification Asked",
                 "continuous/removable/jump verdict never asked; has_value forced by accept filter"),
    SiblingStage("72.13", "72.3", "Inf/Sup Attainment Asked",
                 "inf_att and sup_att verdicts never asked"),
    SiblingStage("72.14", "72.4", "Compactness Asked",
                 "compact/not_compact verdict never asked; pole disclosed as a bare symbol only"),
    SiblingStage("72.15", "72.5", "IVT Bracket Asked",
                 "IVT root-bracket verdict never asked"),
    SiblingStage("72.16", "72.6", "Extreme Value Min/Max Asked",
                 "min or max of f over the interval never asked"),
    SiblingStage("72.17", "72.7", "Uniform Continuity Delta Asked",
                 "Base-point-free delta witness never asked"),
    SiblingStage("72.18", "72.8", "Differentiable Implies Continuous Asked (New Instance)",
                 "Piecewise quadratic at a: continuity gate first, then one-sided derivatives; "
                 "discontinuous / continuous_not_differentiable / differentiable with f'(a)"),
    SiblingStage("72.19", "72.9", "Riemann Sum Value Asked",
                 "Riemann sum value for f over the partition never asked"),
    SiblingStage("72.20", "72.10", "Real-Analysis Assembly Min/Max Asked",
                 "min or max of f over the interval never asked (compact/IVT checks left undisclosed)"),
)

# Band 73 (SIB-71-W72; M71 traces/QUESTIONS-71-84.md band73 rows; c1 builders).
_BAND_73 = (
    SiblingStage("73.9", "73.1", "Gaussian-Rational Expression Value Asked",
                 "w from a rendered Gaussian-rational expression never asked"),
    SiblingStage("73.10", "73.2", "De Moivre Power Asked",
                 "z^n from a De Moivre instance never asked"),
    SiblingStage("73.11", "73.3", "Root-of-Unity Chord Length Asked",
                 "|z_i-z_j|^2 for a disclosed index pair never asked"),
    SiblingStage("73.12", "73.4", "Affine Transform Value Asked",
                 "w=az+b (or az+b then *c) never asked"),
    SiblingStage("73.13", "73.5", "Circle/Line Membership Asked",
                 "on_circle and on_line verdicts never asked; accept filter forces both fields present"),
    SiblingStage("73.14", "73.6", "Conjugate-Pair Forcing Asked (New Instance)",
                 "conj_forced verdict never asked; old instance tied verdict to polynomial degree, so this "
                 "draws a fresh (x-root)(x-s) quadratic family at one fixed degree for both verdicts, reusing "
                 "the parent's conj_pair_gate oracle op unchanged"),
    SiblingStage("73.15", "73.7", "Mobius Value-or-Pole Asked",
                 "Defined value or pole verdict for a Mobius map never asked"),
    SiblingStage("73.16", "73.8", "Complex Assembly Transform Value Asked",
                 "w from the assembly transform never asked; unused root-of-unity index pair disclosed"),
)

# Band 81 (SIB-71-W81; c4 builder, topology of spaces lite).
_BAND_81 = (
    SiblingStage("81.9", "81.1", "Finite Metric Spaces Asked",
                 "Metric verdict never asked"),
    SiblingStage("81.10", "81.2", "Ball Membership Asked",
                 "|B∩P| for the listed points P asked and answered as a count; real-line points disclosed"),
    SiblingStage("81.11", "81.3", "Connectedness Asked",
                 "Connected verdict never asked; union-of-blocks notation fixes the D-16 kind tell"),
    SiblingStage("81.12", "81.4", "Compactness Asked",
                 "Compact verdict never asked; shape=VAL (kind textually determines the verdict, real content)"),
    SiblingStage("81.13", "81.5", "Continuity Asked",
                 "Continuous verdict never asked"),
    SiblingStage("81.14", "81.6", "Graph Path-Connectedness Asked",
                 "Path-connected verdict never asked; goal renamed off the distance-function tag"),
    SiblingStage("81.15", "81.7", "Homeomorphism Asked (New Instance)",
                 "Two topologies on {0,1,2}: open-set count gate, then bijection search in lexicographic order"),
    SiblingStage("81.16", "81.8", "Topology Assembly Asked",
                 "|B(c,r)| never asked (metric + ball assembly)"),
)

# Band 82 (SIB-71-W81; c4 builder, category and structure-preserving maps lite).
_BAND_82 = (
    SiblingStage("82.9", "82.1", "Identity Law Asked",
                 "id_law verdict never asked"),
    SiblingStage("82.10", "82.2", "Composition Law Asked",
                 "composed/composite_neq verdict never asked; not_composable branch excluded by accept filter"),
    SiblingStage("82.11", "82.3", "Commutative Diagram Asked",
                 "commutes/broken verdict never asked"),
    SiblingStage("82.12", "82.4", "Product/Coproduct Value Asked",
                 "Pairing/copairing value at the disclosed element never asked (TERM: old answer was labelled)"),
    SiblingStage("82.13", "82.5", "Functor Preservation Asked",
                 "functorial/violated verdict never asked"),
    SiblingStage("82.14", "82.6", "Naturality Square Asked",
                 "commutes/broken verdict never asked"),
    SiblingStage("82.15", "82.7", "Universal Property Asked",
                 "factors/no_factor verdict never asked"),
    SiblingStage("82.16", "82.8", "Functor Laws Assembly Asked (New Instance)",
                 "Declared F(id_A) and F(g∘f), each corrupted independently: id_law and comp_law"),
)

# Band 83 (SIB-71-W81; c4 builder, cross-domain synthesis II).
_BAND_83 = (
    SiblingStage("83.9", "83.1", "Covariance Eigenvalues Asked",
                 "Eigenvalues of Sigma never asked"),
    SiblingStage("83.10", "83.2", "OLS Uniqueness and Value Asked",
                 "unique-or-no_unique_solution verdict, then beta, never asked"),
    SiblingStage("83.11", "83.3", "CRT Residue Asked",
                 "v mod (m1*m2) never asked (TERM: old answer was labelled)"),
    SiblingStage("83.12", "83.4", "Bounded Minimum Asked",
                 "min x^2 over the range never asked"),
    SiblingStage("83.13", "83.5", "Burnside Orbit Count Asked",
                 "|X/G| never asked"),
    SiblingStage("83.14", "83.6", "Rotation Radius-Squared Asked",
                 "|iz|^2 never asked"),
    SiblingStage("83.15", "83.7", "OLS Beta Asked",
                 "(b0,b1) never asked"),
    SiblingStage("83.16", "83.8", "Maximum Variance Asked",
                 "Larger eigenvalue of Sigma never asked"),
)

# Band 84 (SIB-71-W81; c4 builder, broad proof and verification capstone).
_BAND_84 = (
    SiblingStage("84.11", "84.1", "BFS Layer Count Asked",
                 "Layer count never asked"),
    SiblingStage("84.12", "84.2", "Hypothesis Ledger Asked",
                 "applies/blocked verdict never asked; theorem name dropped from the answer for D-16"),
    SiblingStage("84.13", "84.3", "Inverse Reversal Claim Stated",
                 "(gf)^-1=f^-1 g^-1 claim never stated; question-only fix, checks already carry it"),
    SiblingStage("84.14", "84.4", "Induction Closed-Form Value Asked",
                 "C(n) at a disclosed sampled n asked; the old answer copied the window bounds verbatim"),
    SiblingStage("84.15", "84.5", "Residue Attainment Asked",
                 "attained/no_solution verdict never asked"),
    SiblingStage("84.16", "84.6", "Modular Inverse Asked",
                 "Modular inverse never asked; goal renamed off the gcd/Bezout tag"),
    SiblingStage("84.17", "84.7", "Parity-Square Residue Asked",
                 "n^2 mod 8 asked uniformly; the old lemma answer was fixed 100% by the even/odd word"),
    SiblingStage("84.18", "84.8", "Artifact Handoff Asked",
                 "artifact_accepted/stale verdict never asked"),
    SiblingStage("84.19", "84.9", "Orbit-Stabilizer Product Asked",
                 "|orbit|*|stab| never asked"),
    SiblingStage("84.20", "84.10", "Broad Capstone BFS Layers Asked",
                 "Layer count never asked; BFS root now disclosed"),
)

# Band 77 (SIB-71-W77; c3 builder, numerical methods/approximation lite).
_BAND_77 = (
    SiblingStage("77.9", "77.2", "Relative Error Definedness Asked",
                 "rho or rel_undefined never asked; f'(x) sign now disclosed (magnitude-only caused a trace collision)"),
    SiblingStage("77.10", "77.3", "Bisection Sign-Change Asked",
                 "sign_change/no_sign_change verdict and resulting bracket never asked"),
    SiblingStage("77.11", "77.4", "Newton Step Asked",
                 "zero_derivative verdict or the Newton estimate x1 never asked"),
    SiblingStage("77.12", "77.5", "Quadrature Value Asked",
                 "Trapezoid/midpoint integral estimate never asked"),
    SiblingStage("77.13", "77.6", "Finite Difference Asked",
                 "undefined verdict or the difference quotient D never asked"),
    SiblingStage("77.14", "77.7", "Condition Number Asked",
                 "kappa defined verdict or its value never asked"),
    SiblingStage("77.15", "77.8", "Approximation Assembly Estimate Asked",
                 "Final Newton estimate x1 never asked (bisection+Newton+tolerance, 3-check assembly)"),
)

# Band 78 (SIB-71-W77; c3 builder, information theory/statistical learning lite).
_BAND_78 = (
    SiblingStage("78.10", "78.1", "Entropy or Cross-Entropy Asked",
                 "H(p) or H(p,q) never asked (KL sub-lane excluded by an accept filter)"),
    SiblingStage("78.11", "78.1", "KL Divergence Finiteness Asked",
                 "finite/infinite verdict for D(p||q) never asked (KL sub-lane)"),
    SiblingStage("78.12", "78.2", "Dyadic Mutual Information Asked (New Instance)",
                 "I(X;Y) of a dyadic bijective joint table never asked; no 2x2 table has every cell "
                 "likelihood-ratio a power of two except the independent case (checked exhaustively to "
                 "denominator 128), so this draws a dyadic marginal plus a bijection Y=sigma(X) instead, "
                 "reusing the parent's mi_table_dyadic oracle op"),
    SiblingStage("78.13", "78.3", "MLE Argmax Index Asked",
                 "Index of the likelihood-maximising theta never asked; asks for the index rather than the "
                 "theta value (the value form is a structural leak: it is always a printed candidate)"),
    SiblingStage("78.14", "78.4", "Bias-Variance MSE Asked",
                 "MSE of the estimator never asked"),
    SiblingStage("78.15", "78.5", "Regularized Risk Argmin Asked",
                 "Index of the risk-minimising model never asked"),
    SiblingStage("78.16", "78.6", "Logistic Pre-Activation Asked",
                 "Pre-activation z=w.x+b never asked"),
    SiblingStage("78.17", "78.7", "Brier Score Asked",
                 "Brier score never asked"),
    SiblingStage("78.18", "78.8", "VC Dimension Asked",
                 "VC(H) never asked; the shatter proof's per-labeling witness (drawn independently of the "
                 "sample) is now disclosed, fixing a same-question-different-trace collision"),
    SiblingStage("78.19", "78.9", "Entropy and MLE Assembly Asked",
                 "H(p) and argmax theta never asked (entropy+MLE assembly)"),
)

# Band 79 (SIB-71-W77; c3 builder, modeling/dimensional reasoning lite).
_BAND_79 = (
    SiblingStage("79.9", "79.1", "Dimensional Consistency Asked",
                 "consistent/inconsistent verdict never asked; the companion unit-product's factors are now "
                 "disclosed (fixes a same-question-different-trace collision) and the addend count is pinned "
                 "to 2 (the parent draws 2 or 3)"),
    SiblingStage("79.10", "79.2", "Scale Power Law Asked",
                 "Q(kx)/Q(x) value never asked"),
    SiblingStage("79.11", "79.3", "Nondimensionalization Asked",
                 "dimensionless/not_dimensionless verdict never asked"),
    SiblingStage("79.12", "79.4", "Conservation Balance Asked",
                 "dS/dt never asked"),
    SiblingStage("79.13", "79.5", "Equilibrium State Asked",
                 "Equilibrium x never asked"),
    SiblingStage("79.14", "79.6", "Parameter Sensitivity Asked",
                 "sigma=sum e_i*d_i never asked"),
    SiblingStage("79.15", "79.7", "Model Selection Prediction Asked",
                 "Fitted constant C and the prediction I(r*) never asked"),
    SiblingStage("79.16", "79.8", "Modeling Assembly Asked",
                 "dS/dt, [Q], sigma and Q(kx)/Q(x) never asked (4-check assembly)"),
)

# Band 80 (SIB-71-W77; c3 builder, measure/probability lite).
_BAND_80 = (
    SiblingStage("80.9", "80.1", "Finite Measure Union Asked",
                 "mu(AUB) never asked"),
    SiblingStage("80.10", "80.2", "Simple Integral Asked",
                 "Integral of f dmu never asked"),
    SiblingStage("80.11", "80.3", "Expectation Asked",
                 "E[X] never asked"),
    SiblingStage("80.12", "80.4", "CDF/Survival Asked",
                 "F(t) never asked"),
    SiblingStage("80.13", "80.5", "Density Normalization Asked (New Instance)",
                 "no_c / no_density / density with c and P(W); the query window W is drawn and stated in "
                 "every lane, so it carries no verdict"),
    SiblingStage("80.14", "80.6", "Affine-Transformed Density Asked (New Instance)",
                 "f_Y(y0) at a disclosed point never asked; the old stage's own instance had no honest "
                 "corrected question, so this draws a fresh affine change-of-variable at one disclosed point"),
    SiblingStage("80.15", "80.7", "Expectation via Partition Asked",
                 "E[X] via the tower law never asked"),
    SiblingStage("80.16", "80.8", "Measure Assembly Asked",
                 "mu(AUB), the integral and E[X] never asked (3-check assembly)"),
)

SIBLING_STAGES: tuple[SiblingStage, ...] = (
    *_BAND_71,
    *_BAND_72,
    *_BAND_73,
    *_BAND_74,
    *_BAND_75,
    *_BAND_76,
    *_BAND_77,
    *_BAND_78,
    *_BAND_79,
    *_BAND_80,
    *_BAND_81,
    *_BAND_82,
    *_BAND_83,
    *_BAND_84,
)

SIBLING_STAGE_IDS: frozenset[str] = frozenset(row.stage for row in SIBLING_STAGES)

# Sibling stages that exist (generator, oracle, tests) but fail a gate the
# schedule depends on, so the schedule fragment leaves them out. Each entry says
# which gate and why; it leaves only by fixing the stage, never by deleting the
# reason. The fragment test pins this set.
HELD_SIBLINGS: dict[str, str] = {
    "78.12": (
        "fails the 512-token DSL ceiling on 191/400 draws (every 3x3 table: 573 "
        "tokens; the shared mi_table_dyadic renderer lists each zero cell), and "
        "its answer is a function of the table size (a bijection of a dyadic "
        "law: n=2 gives I=1, n=3 gives I=3/2), so the question's shape predicts "
        "the answer. Needs a new instance design with non-dyadic log terms."
    ),
}

