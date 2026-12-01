"""DRAFTING TOOL: write a draft of the Python API manifest (STYLE.md v2.4 §4.2).

    ./.venv/bin/python scripts/trace_design/api_manifest_draft.py --out configs/api_surface/manifest.yaml

The manifest (`configs/api_surface/manifest.yaml`) is the contract; this script
only drafts it. It lists every public name of `sympy` (top level), `math`,
`itertools` and `fractions` in the running venv, the public `Fraction`
members, the members our records read, and the builtins a bucket teaches. A
name is `keep` when a bucket of the 2026-09-29 plan names it (KEEP below) or a
family file uses it today; every other name is `drop` under the first rule
group (GROUPS, in order) that matches it. The survey counts in the reasons
come from `ignored/api-surface/{wild,our}_calls.json` (gitignored; built by the
2026-09-29 survey, `ignored/api-surface/REPORT.md`).

The script refuses to write a draft in which a name the family files use is
not kept (`api_surface.family_uses`). Edit the manifest by hand afterwards and
check it with `scripts/trace_design/api_coverage.py --check-manifest`; a
re-draft overwrites hand edits, so change KEEP or GROUPS here instead when the
change is a rule.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_data.tool_records import api_surface as A  # noqa: E402

SURVEY = ROOT / "ignored/api-surface"

# The buckets of the plan (/tmp/claude-1000/api/PLAN.md, 2026-09-29), and the
# names the family files use today that no bucket lists (bucket of the bands
# that use them). Members are `.name`; builtins `builtins.name`.
KEEP = {
    "B1": """fractions.Fraction .numerator .denominator .limit_denominator .as_integer_ratio math.floor math.ceil
        sympy.floor sympy.ceiling sympy.Abs sympy.Mod math.prod sympy.prod sympy.Max sympy.Min sympy.Integer
        sympy.Rational sympy.S sympy.root sympy.cbrt""",
    "B2": """sympy.solve sympy.Symbol sympy.symbols sympy.Eq .subs sympy.simplify sympy.collect sympy.Poly sympy.degree
        .coeff .all_coeffs sympy.LC .as_numer_denom sympy.fraction sympy.apart sympy.together sympy.cancel
        sympy.expand sympy.factor sympy.solveset sympy.Interval sympy.solve_univariate_inequality
        sympy.reduce_inequalities sympy.Lt sympy.Le sympy.Gt sympy.Ge sympy.Ne sympy.And sympy.Or sympy.Function
        sympy.exp sympy.ln sympy.log sympy.Piecewise sympy.Sum .doit sympy.summation sympy.im sympy.re
        sympy.conjugate sympy.I sympy.linsolve sympy.nonlinsolve sympy.roots sympy.real_roots sympy.discriminant
        sympy.div sympy.rem sympy.quo sympy.Pow sympy.Mul sympy.Add sympy.sqrt sympy.E sympy.GoldenRatio
        sympy.interpolate sympy.S.Reals .as_set .args sympy.singularities sympy.calculus.util.function_range""",
    "B3": """sympy.factorint sympy.divisors sympy.divisor_count sympy.divisor_sigma sympy.primefactors sympy.isprime
        sympy.primerange sympy.nextprime sympy.prevprime sympy.prime sympy.primepi sympy.totient sympy.mod_inverse
        sympy.igcd sympy.ilcm sympy.gcd sympy.lcm math.gcd math.lcm math.isqrt sympy.ntheory.modular.crt
        sympy.sqrt_mod sympy.n_order sympy.primitive_root sympy.legendre_symbol sympy.jacobi_symbol
        sympy.discrete_log sympy.ntheory.digits sympy.integer_nthroot sympy.perfect_power sympy.multiplicity
        sympy.gcdex sympy.diophantine builtins.pow""",
    "B4": """sympy.binomial sympy.factorial math.comb math.factorial math.perm itertools.permutations
        itertools.combinations itertools.product itertools.combinations_with_replacement itertools.count
        itertools.accumulate itertools.chain itertools.islice sympy.subfactorial sympy.catalan sympy.fibonacci
        sympy.lucas sympy.functions.combinatorial.numbers.stirling sympy.npartitions sympy.multinomial_coefficients
        sympy.ff sympy.rf sympy.harmonic sympy.FiniteSet sympy.Union sympy.Intersection sympy.Complement""",
    "B5": """sympy.sin sympy.cos sympy.tan sympy.cot sympy.sec sympy.asin sympy.acos sympy.atan sympy.atan2 sympy.rad
        sympy.deg sympy.pi sympy.trigsimp sympy.Point sympy.Line sympy.Segment sympy.Circle sympy.Triangle
        sympy.Polygon .distance .midpoint .intersection .area sympy.Matrix .det .inv .rref .eigenvals .T .dot
        .cross .norm .cols .rows sympy.diff sympy.integrate sympy.limit sympy.series sympy.oo sympy.Derivative
        sympy.Integral""",
}
NOT_TOP_LEVEL = {  # bucket names that are not top-level sympy names: the reachable path the manifest lists
    "sympy.ntheory.modular.crt": "sympy.crt does not exist; `import sympy` reaches it as sympy.ntheory.modular.crt",
    "sympy.ntheory.digits": "sympy.digits does not exist; `import sympy` reaches it as sympy.ntheory.digits",
    "sympy.functions.combinatorial.numbers.stirling": "sympy.stirling does not exist; `import sympy` reaches it at this path",
    "sympy.calculus.util.function_range": "not a top-level name; a family file calls it at this path",
    "sympy.S.Reals": "the real line singleton, read through sympy.S",
}

GROUPS = {  # rule group id -> reason; the first group whose test matches a dropped name is its group
    "D-ERROR": "an exception class; a straight-line program never catches (§4.3: no try)",
    "D-MODULE": "a submodule or a re-exported module, not a callable name; a program uses the public names (§4.2)",
    "D-IMPORT": "a name from a module outside the §4.2 import table (decimal); a decimal is Fraction('2.50')",
    "D-FLOAT": "the float path, banned by §4.3 (L26): the answer must be exact",
    "D-PRINT": "printing, code generation or plotting; §4.4 bans output-formatting code and the comparator reads the printed value",
    "D-NAMES": "builds expressions from strings or injects names; the program writes the expression and names each symbol with sympy.symbols (§4.3, L27, L93)",
    "D-INTERNAL": "type machinery, internals or tooling (base classes, decorators, traversal, sorting, caches); no math operation",
    "D-DUP": "a second spelling of a kept name or of a builtin/itertools call; one spelling per operation",
    "D-SPECIAL": "a special function or integral transform outside every curriculum band",
    "D-TOPIC": "a topic outside the curriculum's Python bands (ODE/PDE, logic, tensors, matrix expressions, polynomial domains, assumptions, quaternions, discrete transforms, code generation, ordinals)",
    "D-PROTOCOL": "a numeric-tower protocol member of Fraction (a Fraction is real: conjugate, imag and real are identities)",
    "D-NOBUCKET": "a math operation no bucket of the 2026-09-29 plan names and no record uses; a bucket agent proposes it with evidence before it is kept (PLAN K3)",
}

MATH_FLOAT = set("""acos acosh asin asinh atan atan2 atanh cbrt copysign cos cosh degrees dist e erf erfc exp exp2 expm1 fabs
    fmod frexp fsum gamma hypot inf isclose isfinite isinf isnan ldexp lgamma log log10 log1p log2 modf nan nextafter pi pow
    radians remainder sin sinh sqrt tan tanh tau ulp""".split())
SYMPY_FLOAT = set("Float N nsimplify RealNumber nfloat nsolve nroots lambdify RealField RR list2numpy matrix2numpy".split())
FRACTION_FLOAT = {".from_float"}
PRINT = set("""latex multiline_latex pprint pprint_try_use_unicode pprint_use_unicode pretty pretty_print pager_print print_ccode
    print_fcode print_glsl print_gtk print_jscode print_latex print_maple_code print_mathml print_python print_rcode print_tree
    srepr sstr sstrrepr mathml ccode fcode cxxcode glsl_code jscode julia_code maple_code mathematica_code octave_code rcode
    rust_code pycode python smtlib_code dotprint preview init_printing init_session StrPrinter TableForm textplot plot
    plot_implicit plot_parametric plot_backends""".split())
NAMES = set("sympify parse_expr var symarray numbered_symbols".split())
INTERNAL = set("""Basic Atom AtomicExpr Expr Dummy Wild WildFunction Idx Indexed IndexedBase FunctionClass Predicate AppliedPredicate
    AssumptionsContext UnevaluatedExpr Options Dict Tuple DeferredVector Monomial EmptySequence ord0 Number NumberSymbol
    cacheit memoize_property public threaded xthreaded timed doctest test filldedent default_sort_key ordered sift has_dups
    has_variety topological_sort postorder_traversal preorder_traversal interactive_traversal bottom_up use capture seterr
    SYMPY_DEBUG evaluate lazy_function register_handler remove_handler dict_merge prefixes postfixes rotations flatten
    unflatten group reshape take vectorize epath EPath factor_cache arity count_ops cse Lambda Id ITE""".split())
DUP = set("""Equality Unequality GreaterThan LessThan StrictGreaterThan StrictLessThan ImmutableMatrix ImmutableDenseMatrix
    ImmutableSparseMatrix MutableMatrix MutableDenseMatrix MutableSparseMatrix SparseMatrix Point2D Point3D Line2D Line3D
    Segment2D Segment3D Rel poly cartes subsets variations sieve Sieve gcd_list lcm_list binomial_coefficients
    binomial_coefficients_list product Product Limit Subs Determinant Inverse Transpose Trace transpose adjoint Adjoint
    det trace diag eye zeros ones Reals FallingFactorial RisingFactorial intersection""".split())
SPECIAL = set("""airyai airyaiprime airybi airybiprime appellf1 assoc_laguerre assoc_legendre bessel besseli besselj besselk bessely
    besselsimp beta betainc betainc_regularized chebyshevt chebyshevt_poly chebyshevt_root chebyshevu chebyshevu_poly
    chebyshevu_root Chi Ci DiracDelta digamma dirichlet_eta Ei elliptic_e elliptic_f elliptic_k elliptic_pi erf erf2 erf2inv
    erfc erfcinv erfi erfinv expint exp_polar fresnelc fresnels gamma gegenbauer gegenbauer_poly hankel1 hankel2 Heaviside
    hermite hermite_poly hermite_prob hermite_prob_poly hn1 hn2 hyper hyperexpand jacobi jacobi_normalized jacobi_poly jn
    jn_zeros KroneckerDelta laguerre laguerre_poly LambertW legendre legendre_poly lerchphi LeviCivita Eijk Li li loggamma
    lowergamma marcumq mathieuc mathieucprime mathieus mathieusprime meijerg multigamma periodic_argument polar_lift polarify
    polygamma polylog principal_branch riemann_xi Shi Si sinc SingularityFunction singularityintegrate stieltjes trigamma
    unbranched_argument unpolarify uppergamma Ynm Ynm_c yn Znm zeta CosineTransform FourierTransform HankelTransform
    InverseCosineTransform InverseFourierTransform InverseHankelTransform InverseLaplaceTransform InverseMellinTransform
    InverseSineTransform LaplaceTransform MellinTransform SineTransform cosine_transform fourier_transform hankel_transform
    inverse_cosine_transform inverse_fourier_transform inverse_hankel_transform inverse_laplace_transform
    inverse_mellin_transform inverse_sine_transform laplace_transform laplace_correspondence laplace_initial_conds
    mellin_transform sine_transform fourier_series fps bspline_basis bspline_basis_set interpolating_spline""".split())
TOPIC = set("""dsolve pdsolve classify_ode classify_pde checkodesol checkpdesol ode_order pde_separate pde_separate_add
    pde_separate_mul homogeneous_order euler_equations wronskian rsolve rsolve_hyper rsolve_poly rsolve_ratio
    satisfiable to_cnf to_dnf to_nnf SOPform POSform simplify_logic bool_map Equivalent Implies Nand Nor Not Xor true false
    Array DenseNDimArray ImmutableDenseNDimArray ImmutableSparseNDimArray MutableDenseNDimArray MutableSparseNDimArray
    NDimArray SparseNDimArray tensorproduct tensorcontraction tensordiagonal permutedims derive_by_array
    get_contraction_structure get_indices MatrixSymbol MatrixExpr MatAdd MatMul MatPow BlockMatrix BlockDiagMatrix
    block_collapse blockcut DiagMatrix DiagonalMatrix DiagonalOf DotProduct FunctionMatrix HadamardPower HadamardProduct
    hadamard_product Identity KroneckerProduct kronecker_product MatrixPermute MatrixSlice OneMatrix Permanent
    PermutationMatrix ZeroMatrix matrix_symbols matrix_multiply_elementwise MatrixBase AlgebraicField ComplexField Domain
    ExpressionDomain FF FF_gmpy FF_python FiniteField FractionField GF GMPYFiniteField GMPYIntegerRing GMPYRationalField
    IntegerRing PolynomialRing PythonFiniteField PythonIntegerRing PythonRational QQ_gmpy QQ_python RationalField ZZ_gmpy
    ZZ_python CC EX EXRAW QQ QQ_I ZZ ZZ_I ring sring field sfield vring vfield xring xfield construct_domain grevlex grlex
    lex igrevlex igrlex ilex itermonomials groebner GroebnerBasis is_zero_dimensional reduced galois_group primitive_element
    field_isomorphism to_number_field minimal_polynomial minpoly AlgebraicNumber round_two prime_decomp prime_valuation
    ask Q refine assuming check_assumptions failing_assumptions Quaternion fft ifft ntt intt fwht ifwht mobius_transform
    inverse_mobius_transform convolution covering_product intersecting_product finite_diff_weights apply_finite_diff
    differentiate_finite OmegaPower Ordinal PurePoly parallel_poly_from_expr poly_from_expr swinnerton_dyer_poly
    cyclotomic_poly symmetric_poly random_poly interpolating_poly rational_interpolate randMatrix randprime rot_axis1
    rot_axis2 rot_axis3 rot_ccw_axis1 rot_ccw_axis2 rot_ccw_axis3 rot_givens casoratian hessian jordan_cell GramSchmidt
    banded diagonalize_vector det_quick inv_quick line_integrate gruntz""".split())


def classify(name: str, obj) -> str:
    """The drop group of a public name that no bucket keeps."""
    short = name.rsplit(".", 1)[-1]
    if isinstance(obj, type) and issubclass(obj, BaseException):
        return "D-ERROR"
    import types
    if isinstance(obj, types.ModuleType):
        return "D-MODULE"
    if name == "fractions.Decimal":
        return "D-IMPORT"
    if name.startswith("math."):
        return "D-FLOAT" if short in MATH_FLOAT else "D-NOBUCKET"
    if name in FRACTION_FLOAT or name == ".from_decimal":
        return "D-FLOAT" if name in FRACTION_FLOAT else "D-IMPORT"
    if name in {".conjugate", ".imag", ".real"}:
        return "D-PROTOCOL"
    if name.startswith("sympy."):
        for gid, names in (("D-FLOAT", SYMPY_FLOAT), ("D-PRINT", PRINT), ("D-NAMES", NAMES), ("D-INTERNAL", INTERNAL),
                           ("D-DUP", DUP), ("D-SPECIAL", SPECIAL), ("D-TOPIC", TOPIC)):
            if short in names:
                return gid
    return "D-NOBUCKET"


def survey() -> tuple:
    wild = json.loads((SURVEY / "wild_calls.json").read_text())["pooled"]
    ours = json.loads((SURVEY / "our_calls.json").read_text())
    return wild, ours


def evidence(name: str, wild: dict, ours: dict) -> str:
    n_wild, n_ours = wild["n_parsed"], ours["n_parsed"]
    if name.startswith("."):
        m = name[1:]
        w = wild["method_call_programs"].get(m, 0) + wild["attr_probe_programs"].get(m, 0)
        o = ours["method_call_programs"].get(m, 0) + ours["attr_probe_programs"].get(m, 0)
    else:
        key = name.replace("builtins.", "")
        w, o = wild["module_call_programs"].get(key, 0), ours["module_call_programs"].get(key, 0)
    return f"wild {100 * w / n_wild:.2f}% of {n_wild:,} programs, ours {o} of {n_ours:,} (survey 2026-09-29)"


def draft() -> str:
    import fractions

    import sympy

    wild, ours = survey()
    keep = {}
    for bucket, text in KEEP.items():
        for name in text.split():
            keep.setdefault(name, bucket)  # a name in two buckets keeps the first (sympy.Mod: B1 and B3)
    live = A.live_public_names()
    names = A.required_names()
    for name in keep:
        if name not in names:
            names.append(name)
    man_for_scan = A.Manifest(Path("draft"), sympy.__version__, dict(GROUPS),
                              {n: A.Entry(n, "keep", "draft", keep[n], 3) for n in keep})
    used = A.family_uses(None, man_for_scan)
    missing = sorted(n for n in used if n not in keep and not n.startswith("builtins."))
    if missing:
        raise SystemExit(f"the family files use names no KEEP bucket lists: {missing}; add each to its bucket")
    modules = {"sympy": sympy, "fractions": fractions}
    import itertools
    import math
    modules.update({"math": math, "itertools": itertools})
    lines = [
        "# The Python API surface of tool records (STYLE.md v2.4 §4.2, lint L94).",
        "# Drafted by scripts/trace_design/api_manifest_draft.py, then owned by hand; check with",
        "#   ./.venv/bin/python scripts/trace_design/api_coverage.py --check-manifest",
        "# One entry per public name of sympy (top level), math, itertools, fractions, per public Fraction member",
        "# (`.name`), per member our programs read (`.name`), and per builtin a bucket teaches (`builtins.name`).",
        "# keep: a program may use it (L94) and coverage wants min_shapes distinct program shapes (api_coverage.py).",
        "# drop: the reason starts with its rule group id (groups below).",
        f"sympy_version: {sympy.__version__}",
        "groups:",
    ]
    lines += [f"  {gid}: {json.dumps(reason, ensure_ascii=False)}" for gid, reason in GROUPS.items()]
    lines.append("entries:")

    def order(n):
        kind = 2 if n.startswith(".") else 3 if n.startswith("builtins.") else 1
        mod = n.split(".", 1)[0]
        return (kind, A.MODULES.index(mod) if kind == 1 and mod in A.MODULES else 0, n.lower(), n)

    counts = {"keep": 0, "drop": 0}
    for name in sorted(set(names), key=order):
        if name in keep:
            why = f"{keep[name]} bucket (plan 2026-09-29)" if name not in used else f"{keep[name]}; used by the family files today"
            if name in NOT_TOP_LEVEL:
                why += f"; {NOT_TOP_LEVEL[name]}"
            entry = {"name": name, "status": "keep", "bucket": keep[name], "min_shapes": 3,
                     "reason": f"{why}; {evidence(name, wild, ours)}"}
        else:
            if name.startswith("."):
                obj = getattr(fractions.Fraction, name[1:], None)
            else:
                mod, _, short = name.partition(".")
                obj = getattr(modules[mod], short)
            gid = classify(name, obj)
            entry = {"name": name, "status": "drop", "bucket": "none", "min_shapes": 0, "reason": f"{gid}: {GROUPS[gid]}"}
        counts[entry["status"]] += 1
        lines.append("  - {name: %s, status: %s, bucket: %s, min_shapes: %d, reason: %s}" % (
            json.dumps(entry["name"]), entry["status"], entry["bucket"], entry["min_shapes"],
            json.dumps(entry["reason"], ensure_ascii=False)))
    print(f"draft: {counts['keep']} keep, {counts['drop']} drop, {len(live['sympy'])} sympy names", file=sys.stderr)
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(draft())
    return 0


if __name__ == "__main__":
    sys.exit(main())
