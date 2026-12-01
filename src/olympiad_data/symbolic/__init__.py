"""Exact symbolic derivation engine for the Olympiad curriculum.

A derivation generator, NOT a CAS: every operation's primary output is a
step :class:`~olympiad_data.symbolic.ledger.Ledger` whose lines map 1:1 onto
the trace-DSL verbs; the final value is a by-product.  Exact arithmetic only
(integers, rationals, radicals, π, e — no floats), canonical normal form,
zero randomness: identical input → byte-identical ledger.

Supersedes ``utils/exact_polynomial.py`` for new work (that module is frozen
with its existing callers).  Design doc:
``.agents/notes/archived/ai-notes/07-29-2026/Atom-Inventory/02-symbolic-engine.md``.
"""

from .expr import (  # noqa: F401
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    E, HALF, NEG_ONE, ONE, PI, TWO, X, ZERO,
    Expr, add, contains_var, degree, div, eval_at, exp, expand, free_vars,
    from_fraction, fun, is_int, is_num, mul, neg, num, poly_coeffs,
    poly_expr, pow_, sqrt, struct_key, sub, subst, to_fraction, var,
)
from .render import render  # noqa: F401
from .ledger import Ledger, LedgerError  # noqa: F401
from .diff import (  # noqa: F401
    derivative, derivative_ledger, implicit_diff_ledger,
    inverse_derivative_ledger, log_diff_ledger, nth_derivative_ledger,
)
from .integrate import (  # noqa: F401
    NotIntegrable, antiderivative, antiderivative_ledger,
    definite_integral_ledger, improper_integral_ledger, trig_sub_ledger,
)
from .limits import (  # noqa: F401
    INF, NEG_INF, NoLimit, limit_at_infinity, limit_infinity_ledger,
    limit_ledger, one_sided_limit_ledger, squeeze_ledger,
)
from .series import (  # noqa: F401
    alternating_series_ledger, geometric_series_ledger,
    integral_test_ledger, limit_comparison_ledger, p_series_ledger,
    power_series_radius_ledger, ratio_test_ledger, root_test_ledger,
    taylor_ledger,
)
from .trig import (  # noqa: F401
    angle_addition_ledger, double_angle_ledger, exact_value_ledger,
    half_angle_ledger, product_to_sum_ledger, pythagorean_ledger,
    sum_to_product_ledger, triple_angle_ledger, weierstrass_ledger,
)
from .solve import (  # noqa: F401
    exp_solve_ledger, linear_solve_ledger, poly_solve_ledger,
    quadratic_solve_ledger, trig_solve_ledger,
)
from .multivar import (  # noqa: F401
    chain_rule_ledger, critical_points_ledger, directional_derivative_ledger,
    double_integral_ledger, gradient_ledger, hessian_ledger,
    lagrange_ledger, partial_ledger, polar_integral_ledger,
)
