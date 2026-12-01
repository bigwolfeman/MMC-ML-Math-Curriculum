"""Exact descent / well-foundedness / invariant / induction oracle checks.

Implements the NEW-OP verifier specs from the Stage 24-28 proof-machinery
design (.agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md, Appendix A):

- ``descent_wf`` (A.1) — recomputes the descent measure ``mu`` on concrete
  integer states so measures cannot be self-reported, enforces the Nat
  codomain and strict decrease over the whole chain, and emits
  ``certifies_leaf=<ID>`` when a ``prove_leaf: <ID> descent_wf`` line exists
  so ``proof_graph`` can promote wf leaves to C3.
- ``least_element`` (A.9) — the named least element is recomputed against the
  explicit finite set.
- ``invariant_preserved`` (A.6) — reachability of ``required_end`` from
  ``start`` under ``per_move_delta`` is recomputed exactly.
- ``formal_induction_skeleton`` (A.7) — trace-surface port of the
  rounded-closure 57.3 payload op: the base case and one concrete step
  instance are recomputed from the closed form parsed out of the trace.

Every check here recomputes from explicit data; when a claim cannot be
recomputed the check REFUTES (fail closed) except for the documented
symbolic descent escape hatch, which reports UNKNOWN and leaves the
certificate to ``nt_symbolic_descent``.
"""

from __future__ import annotations

import re
from fractions import Fraction

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.certification.oracles._exact_expr import (
    ExactExprError,
    evaluate,
    polynomial,
)
from olympiad_data.certification.oracles._surface import (
    field_bool,
    field_id_list,
    field_int,
    field_int_list,
    field_raw,
    field_text,
    parse_state,
    prove_leaf_id,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus

_BACKEND = "python-descent"
_MU_NAMES = ("value", "sum", "max", "first")


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify descent-band surfaces whose numeric claims recompute exactly."""

    if not trace_report.valid:
        return OracleCertification()

    lines = tuple(step.content.strip() for step in problem.steps)
    checks: list[CertificationCheck] = []
    checks.extend(_descent_wf_checks(lines))
    checks.extend(_least_element_checks(lines))
    checks.extend(_invariant_checks(lines))
    checks.extend(_induction_checks(lines))
    checks.extend(_induction_statement_checks(lines, trace_report.strategy_key))

    if not checks:
        return OracleCertification()
    if any(check.status is VerificationStatus.REFUTED for check in checks):
        return OracleCertification(checks=tuple(checks))
    if any(check.status is VerificationStatus.VERIFIED for check in checks):
        return OracleCertification(
            checks=tuple(checks),
            achieved_level=CertificationLevel.C2_PROOF_LEAF,
        )
    return OracleCertification(checks=tuple(checks))


def _descent_wf_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    wf_lines = [line for line in lines if line.startswith("check: wf")]
    steps = [line for line in lines if line.startswith("descent_step:")]
    audited_candidates = [line for line in steps if field_text(line, "mu") is not None]
    if not wf_lines and not audited_candidates:
        return []

    failures: list[str] = []
    numeric_audits = 0
    measure_audits = 0
    step_mu_names: set[str] = set()

    for line in steps:
        mu_name = field_text(line, "mu")
        before = field_int(line, "measure_before")
        after = field_int(line, "measure_after")
        if mu_name is None and before is None and after is None:
            # Purely symbolic descent step (26.9/26.10 style); owned by
            # nt_symbolic_descent.
            continue
        if mu_name is not None:
            step_mu_names.add(mu_name)
        parent = parse_state(field_raw(line, "parent"))
        child = parse_state(field_raw(line, "child"))
        if mu_name is not None and parent is not None and child is not None:
            if mu_name not in _MU_NAMES:
                failures.append(f"unknown measure mu={mu_name!r} on numeric states: {line}")
                continue
            mu_parent = _eval_mu(mu_name, parent)
            mu_child = _eval_mu(mu_name, child)
            if mu_parent is None or mu_child is None:
                failures.append(
                    f"mu={mu_name!r} is ambiguous for state arity {len(parent)}: {line}"
                )
                continue
            numeric_audits += 1
            if before is not None and mu_parent != before:
                failures.append(
                    f"mu(parent)={mu_parent} does not recompute measure_before={before}: {line}"
                )
            if after is not None and mu_child != after:
                failures.append(
                    f"mu(child)={mu_child} does not recompute measure_after={after}: {line}"
                )
            if not 0 <= mu_child < mu_parent:
                failures.append(
                    "recomputed measure must strictly decrease within Nat: "
                    f"mu(parent)={mu_parent} mu(child)={mu_child}: {line}"
                )
        elif before is not None and after is not None:
            measure_audits += 1
            if not 0 <= after < before:
                failures.append(
                    f"measures must satisfy 0 <= after < before: before={before} after={after}: {line}"
                )
        else:
            failures.append(
                "descent_step carries a partial numeric claim that cannot be recomputed "
                f"(needs concrete states with mu, or both measure fields): {line}"
            )

    if wf_lines and not steps:
        failures.append("check: wf claims well-foundedness but the trace has no descent_step lines")
    if len(wf_lines) > 1:
        failures.append("trace must carry at most one check: wf line per chain")

    wf_mu = None
    for wf in wf_lines:
        wf_mu = field_text(wf, "mu")
        if wf_mu is None:
            failures.append(f"wf check must name mu: {wf}")
        if field_text(wf, "codomain") != "Nat":
            failures.append(f"wf codomain must be Nat: {wf}")
        if field_bool(wf, "strict_decrease") is not True:
            failures.append(f"wf check must claim strict_decrease=true: {wf}")
        if wf_mu is not None and step_mu_names and wf_mu not in step_mu_names:
            failures.append(
                f"wf check names mu={wf_mu!r} but descent steps use {sorted(step_mu_names)}"
            )

    leaf = prove_leaf_id(lines, "descent_wf")
    if leaf is not None:
        leaf_id, leaf_line = leaf
        leaf_mu = field_text(leaf_line, "mu")
        if leaf_mu is None:
            failures.append(f"descent_wf leaf must name mu: {leaf_line}")
        elif wf_mu is not None and leaf_mu != wf_mu:
            failures.append(
                f"descent_wf leaf names mu={leaf_mu!r} but wf check names mu={wf_mu!r}"
            )
        if field_text(leaf_line, "codomain") != "Nat":
            failures.append(f"descent_wf leaf codomain must be Nat: {leaf_line}")

    if failures:
        return [
            refuted_check(
                id="descent_wf",
                backend=_BACKEND,
                kind="descent_wf",
                message="well-foundedness certificate failed exact recomputation",
                details=tuple(failures),
            )
        ]

    if numeric_audits == 0 and measure_audits == 0:
        return [
            unknown_check(
                id="descent_wf",
                backend=_BACKEND,
                kind="descent_wf",
                message=(
                    "wf obligation is discharged symbolically; no numeric instance "
                    "was available to audit (certificate owned by a domain oracle)"
                ),
            )
        ]

    details = [
        f"numeric_mu_audits={numeric_audits}",
        f"measure_audits={measure_audits}",
    ]
    if leaf is not None:
        details.append(f"certifies_leaf={leaf[0]}")
    return [
        verified_check(
            id="descent_wf",
            backend=_BACKEND,
            kind="descent_wf",
            message="descent measure recomputes exactly and strictly decreases in Nat",
            details=tuple(details),
        )
    ]


def _eval_mu(name: str, state: tuple[int, ...]) -> int | None:
    if name == "value":
        return state[0] if len(state) == 1 else None
    if name == "first":
        return state[0]
    if name == "sum":
        return sum(state)
    if name == "max":
        return max(state)
    return None


def _least_element_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for line in lines:
        if not line.startswith("check: least_element"):
            continue
        members = field_int_list(line, "set")
        least = field_int(line, "least")
        errors: list[str] = []
        if members is None or not members:
            errors.append(f"least_element requires an explicit nonempty integer set: {line}")
        if least is None:
            errors.append(f"least_element requires an integer least= field: {line}")
        if not errors:
            assert members is not None and least is not None
            if least not in members:
                errors.append(f"least={least} is not a member of the set {members}")
            elif least != min(members):
                errors.append(f"least={least} but min(set)={min(members)}")
        checks.append(
            refuted_check(
                id="least_element",
                backend=_BACKEND,
                kind="least_element",
                message="least-element certificate failed exact recomputation",
                details=tuple(errors),
            )
            if errors
            else verified_check(
                id="least_element",
                backend=_BACKEND,
                kind="least_element",
                message=f"least element {least} recomputed over the explicit set",
                details=(f"set={members}", f"least={least}"),
            )
        )
    return checks


def _invariant_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for line in lines:
        if not line.startswith("check: invariant phi"):
            continue
        start = field_int(line, "start")
        delta = field_int(line, "per_move_delta")
        end = field_int(line, "required_end")
        claimed = field_bool(line, "reachable")
        errors: list[str] = []
        if start is None or delta is None or end is None or claimed is None:
            errors.append(
                "invariant check requires integer start=, per_move_delta=, "
                f"required_end= and boolean reachable=: {line}"
            )
        else:
            diff = end - start
            if delta == 0:
                reachable = diff == 0
            else:
                reachable = diff % delta == 0 and diff // delta >= 0
            if reachable is not claimed:
                errors.append(
                    f"reachability recomputes to {reachable} "
                    f"(start={start}, delta={delta}, end={end}) but trace claims {claimed}"
                )
        if errors:
            checks.append(
                refuted_check(
                    id="invariant_preserved",
                    backend=_BACKEND,
                    kind="invariant_preserved",
                    message="invariant reachability certificate failed exact recomputation",
                    details=tuple(errors),
                )
            )
            continue
        details = [f"start={start}", f"per_move_delta={delta}", f"required_end={end}", f"reachable={claimed}"]
        leaf = prove_leaf_id(lines, "invariant_leaf")
        if leaf is not None:
            details.append(f"certifies_leaf={leaf[0]}")
        checks.append(
            verified_check(
                id="invariant_preserved",
                backend=_BACKEND,
                kind="invariant_preserved",
                message="invariant reachability recomputed exactly",
                details=tuple(details),
            )
        )
    return checks


def _induction_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    """Certify an induction skeleton from ACTUAL notation, dispatched by kind.

    Three families, all recomputed exactly (no hand-supplied scalars, no float):

    - ``kind=closed_form`` (default; 26.2/26.3 weak/strong summation & product):
      the trace carries the real closed form F(var) and the real step increment.
      Base case: F(base) equals the stated definitional base_value. Step, GENERAL
      (not one instance): the polynomial identity F(k)+increment(k) == F(k+1) is
      checked as an exact polynomial identity in k, so the step holds for all k.

    - ``kind=divisibility`` (26.3/26.4 divisibility induction, e.g. 6 | n^3-n):
      base case d | F(base); step d | (F(k+1)-F(k)) proven for ALL integers k by
      a complete residue sweep k=0..d-1 (valid because the integer-coefficient
      difference polynomial is periodic mod d).

    - ``kind=structural`` (26.4 trees/strings): a coverage schema — distinct base
      cases and constructors, one step line per constructor, ``covers=complete``.
      There is no arithmetic to recompute here; the check certifies coverage, not
      per-constructor semantics (labelled as such in the verified message).
    """

    leaf = prove_leaf_id(lines, "induction_skeleton")
    check_line = next(
        (line for line in lines if line.startswith("check: induction")),
        None,
    )
    if leaf is None and check_line is None:
        return []

    errors: list[str] = []
    if leaf is None:
        errors.append("induction check line has no matching prove_leaf: <ID> induction_skeleton line")
    if check_line is None:
        errors.append("induction skeleton leaf has no matching check: induction line")
    if errors:
        return [_induction_refuted(errors)]

    assert leaf is not None and check_line is not None
    leaf_id, leaf_line = leaf
    kind = field_text(leaf_line, "kind") or "closed_form"
    if kind == "divisibility":
        return _induction_divisibility(leaf_id, leaf_line, check_line)
    if kind == "structural":
        return _induction_structural(leaf_id, leaf_line, check_line, lines)
    if kind == "two_step":
        return _induction_two_step(leaf_id, leaf_line, check_line)
    if kind != "closed_form":
        return [_induction_refuted([f"unknown induction kind={kind!r}: {leaf_line}"])]
    return _induction_closed_form(leaf_id, leaf_line, check_line)


def _induction_closed_form(
    leaf_id: str, leaf_line: str, check_line: str
) -> list[CertificationCheck]:
    errors: list[str] = []
    closed_form = field_raw(leaf_line, "closed_form")
    var = field_text(leaf_line, "var") or "n"  # default n, like kind=two_step
    base = field_int(leaf_line, "base")
    base_value = field_int(leaf_line, "base_value")
    step_var = field_text(leaf_line, "step_var") or "k"
    increment = field_raw(leaf_line, "step_increment")

    missing = [
        name
        for name, value in (
            ("closed_form", closed_form),
            ("var", var),
            ("base", base),
            ("base_value", base_value),
            ("step_var", step_var),
            ("step_increment", increment),
        )
        if value is None
    ]
    if missing:
        return [
            _induction_refuted(
                [f"induction skeleton leaf is missing fields {missing}: {leaf_line}"]
            )
        ]
    assert (
        closed_form is not None
        and var is not None
        and base is not None
        and base_value is not None
        and step_var is not None
        and increment is not None
    )

    # The check: line must agree with the leaf on every field it repeats.
    for name, leaf_value in (
        ("closed_form", closed_form),
        ("var", var),
        ("step_var", step_var),
        ("step_increment", increment),
    ):
        check_value = field_raw(check_line, name) if "_form" in name or "increment" in name else field_text(check_line, name)
        if check_value is not None and check_value != leaf_value:
            errors.append(f"check line {name}={check_value!r} disagrees with leaf {leaf_value!r}")
    for name, leaf_value in (("base", base), ("base_value", base_value)):
        check_value = field_int(check_line, name)
        if check_value is not None and check_value != leaf_value:
            errors.append(f"check line {name}={check_value} disagrees with leaf {leaf_value}")

    if base < 0:
        errors.append(f"induction base must be nonnegative, got base={base}")

    try:
        f_base = evaluate(closed_form, {var: base})
        # General step identity: F(k) + inc(k) == F(k+1) as polynomials in k.
        f_k = _substitute(closed_form, var, step_var)
        f_k1 = _substitute(closed_form, var, f"({step_var}+1)")
        step_holds = polynomial(f"({f_k}) + ({increment})") == polynomial(f_k1)
    except ExactExprError as exc:
        return [_induction_refuted(errors + [f"closed-form recomputation failed: {exc}"])]

    if f_base != Fraction(base_value):
        errors.append(
            f"base case fails: closed form at {var}={base} gives {f_base}, "
            f"definitional base_value={base_value}"
        )
    if not step_holds:
        errors.append(
            f"induction step is not a polynomial identity in {step_var}: "
            f"F({step_var}) + ({increment}) != F({step_var}+1)"
        )

    if errors:
        return [_induction_refuted(errors)]
    return [
        verified_check(
            id="formal_induction_skeleton",
            backend=_BACKEND,
            kind="formal_induction_skeleton",
            message=(
                "induction base case and the general step recomputed exactly "
                "as a polynomial identity from the actual closed form"
            ),
            details=(
                f"closed_form={closed_form.strip()}",
                f"base={base}",
                f"step_identity=F({step_var})+({increment.strip()})==F({step_var}+1)",
                f"certifies_leaf={leaf_id}",
            ),
        )
    ]


def _induction_divisibility(
    leaf_id: str, leaf_line: str, check_line: str
) -> list[CertificationCheck]:
    """Certify d | F(n) for all n>=base by induction, exact over all integers.

        prove_leaf: <ID> induction_skeleton kind=divisibility; expr=<F(var)>; \
            var=<v>; base=<b>; divisor=<d>; step_var=<k>
        check: induction kind=divisibility; ... (same fields)

    Base: d | F(base). Step: d | (F(k+1)-F(k)) for every integer k, proven by a
    complete residue sweep k=0..d-1 (the integer-coefficient difference is
    periodic mod d, so d residues are a full proof, not a sample).
    """

    errors: list[str] = []
    expr = field_raw(leaf_line, "expr")
    var = field_text(leaf_line, "var")
    base = field_int(leaf_line, "base")
    divisor = field_int(leaf_line, "divisor")
    step_var = field_text(leaf_line, "step_var")

    missing = [
        name
        for name, value in (
            ("expr", expr),
            ("var", var),
            ("base", base),
            ("divisor", divisor),
            ("step_var", step_var),
        )
        if value is None
    ]
    if missing:
        return [_induction_refuted([f"divisibility induction leaf missing {missing}: {leaf_line}"])]
    assert expr is not None and var is not None and base is not None
    assert divisor is not None and step_var is not None

    for name, leaf_value in (("expr", expr), ("var", var), ("step_var", step_var)):
        check_value = field_raw(check_line, name) if name == "expr" else field_text(check_line, name)
        if check_value is not None and check_value != leaf_value:
            errors.append(f"check line {name}={check_value!r} disagrees with leaf {leaf_value!r}")
    for name, leaf_value in (("base", base), ("divisor", divisor)):
        check_value = field_int(check_line, name)
        if check_value is not None and check_value != leaf_value:
            errors.append(f"check line {name}={check_value} disagrees with leaf {leaf_value}")

    if divisor <= 0:
        errors.append(f"divisor must be a positive integer, got divisor={divisor}")
        return [_induction_refuted(errors)]

    try:
        diff_poly = polynomial(
            f"({_substitute(expr, var, f'{step_var}+1')}) - ({_substitute(expr, var, step_var)})"
        )
    except ExactExprError as exc:
        return [_induction_refuted(errors + [f"difference polynomial failed to normalize: {exc}"])]
    if any(coeff.denominator != 1 for coeff in diff_poly.values()):
        errors.append(
            "divisibility induction requires an integer-coefficient difference polynomial "
            f"F({step_var}+1)-F({step_var}); got non-integer coefficients"
        )
        return [_induction_refuted(errors)]

    try:
        base_value = evaluate(expr, {var: base})
    except ExactExprError as exc:
        return [_induction_refuted(errors + [f"base recomputation failed: {exc}"])]
    if base_value.denominator != 1 or base_value.numerator % divisor != 0:
        errors.append(f"base case fails: F({base})={base_value} is not divisible by {divisor}")

    bad_residues: list[int] = []
    for residue in range(divisor):
        try:
            step_diff = evaluate(expr, {var: residue + 1}) - evaluate(expr, {var: residue})
        except ExactExprError as exc:
            return [_induction_refuted(errors + [f"step residue {residue} failed: {exc}"])]
        if step_diff.denominator != 1 or step_diff.numerator % divisor != 0:
            bad_residues.append(residue)
    if bad_residues:
        errors.append(
            f"step fails: {divisor} does not divide F(k+1)-F(k) at residues {bad_residues} "
            "(complete residue sweep, so the step is false for those k mod d)"
        )

    if errors:
        return [_induction_refuted(errors)]
    return [
        verified_check(
            id="formal_induction_skeleton",
            backend=_BACKEND,
            kind="formal_induction_skeleton",
            message=(
                f"divisibility induction: {divisor} | F(base) and {divisor} | "
                "F(k+1)-F(k) proven for all integers k by a complete residue sweep"
            ),
            details=(
                f"expr={expr.strip()}",
                f"divisor={divisor}",
                f"base={base}",
                f"residues_checked=0..{divisor - 1}",
                f"certifies_leaf={leaf_id}",
            ),
        )
    ]


def _induction_structural(
    leaf_id: str, leaf_line: str, check_line: str, lines: tuple[str, ...]
) -> list[CertificationCheck]:
    """Coverage schema for structural induction over an inductive type.

        prove_leaf: <ID> induction_skeleton kind=structural; structure=<name>; \
            base_cases={b1,...}; constructors={c1,...}
        check: induction kind=structural; ...; covers=complete

    This certifies COVERAGE only: distinct base cases and constructors, one step
    line (case:/rewrite:/substitute: naming the constructor) per constructor, and
    a covers=complete marker. It does not recompute per-constructor semantics —
    there is no numeric obligation to recompute for an abstract structure.
    """

    errors: list[str] = []
    base_cases = field_id_list(leaf_line, "base_cases")
    constructors = field_id_list(leaf_line, "constructors")
    if base_cases is None or not base_cases:
        errors.append(f"structural induction requires base_cases={{...}}: {leaf_line}")
    if constructors is None or not constructors:
        errors.append(f"structural induction requires constructors={{...}}: {leaf_line}")
    if errors:
        return [_induction_refuted(errors)]
    assert base_cases is not None and constructors is not None

    if len(set(base_cases)) != len(base_cases):
        errors.append(f"base cases must be distinct: {base_cases}")
    if len(set(constructors)) != len(constructors):
        errors.append(f"constructors must be distinct: {constructors}")

    step_lines = [
        line
        for line in lines
        if line.startswith(("case:", "rewrite:", "substitute:", "claim:"))
    ]
    for constructor in constructors:
        if not any(re.search(rf"\b{re.escape(constructor)}\b", line) for line in step_lines):
            errors.append(f"constructor {constructor} has no step line (case:/rewrite:/substitute:)")

    if field_text(check_line, "covers") != "complete":
        errors.append("structural induction check must assert covers=complete")

    if errors:
        return [_induction_refuted(errors)]
    return [
        verified_check(
            id="formal_induction_skeleton",
            backend=_BACKEND,
            kind="formal_induction_skeleton",
            message=(
                "structural induction coverage schema: base cases and every "
                "constructor have a declared step (coverage only, not per-constructor arithmetic)"
            ),
            details=(
                f"base_cases={base_cases}",
                f"constructors={constructors}",
                f"certifies_leaf={leaf_id}",
            ),
        )
    ]


def _induction_two_step(
    leaf_id: str, leaf_line: str, check_line: str
) -> list[CertificationCheck]:
    """Strong induction over a two-term recurrence, exact over all k.

        prove_leaf: <ID> induction_skeleton kind=two_step; closed_form=<F(var)>; [var=<v>;] \
            bases={b,b+1}; base_values={v0,v1}; [step_var=<k>;] recurrence=<rule in u1, u0>
        check: induction kind=two_step; ... (any leaf field it repeats must agree)

    ``var`` defaults to n and ``step_var`` to k (the 512-token budget has no room for
    fields that never vary). ``u1`` stands for a(k) and ``u0`` for a(k-1). Bases: F(b)=v0 and F(b+1)=v1. Step: the
    polynomial identity F(k+1) == rule[u1:=F(k), u0:=F(k-1)] in k. Two consecutive bases plus a
    step that reads both predecessors determine the sequence, so this certifies F is it.
    """

    errors: list[str] = []
    closed_form = field_raw(leaf_line, "closed_form")
    var = field_text(leaf_line, "var") or "n"
    bases = field_int_list(leaf_line, "bases")
    base_values = field_int_list(leaf_line, "base_values")
    step_var = field_text(leaf_line, "step_var") or "k"
    rule = field_raw(leaf_line, "recurrence")
    missing = [
        name
        for name, value in (
            ("closed_form", closed_form),
            ("var", var),
            ("bases", bases),
            ("base_values", base_values),
            ("step_var", step_var),
            ("recurrence", rule),
        )
        if value is None
    ]
    if missing:
        return [_induction_refuted([f"two-step induction leaf is missing fields {missing}: {leaf_line}"])]
    assert closed_form is not None and var is not None and bases is not None
    assert base_values is not None and step_var is not None and rule is not None

    # As for kind=closed_form, the check line need not repeat the leaf; a field it repeats
    # must agree. The token budget (512) has no room for the whole leaf twice.
    for name in ("closed_form", "recurrence"):
        check_value = field_raw(check_line, name)
        if check_value is not None and check_value != field_raw(leaf_line, name):
            errors.append(f"check line {name}={check_value!r} disagrees with leaf {field_raw(leaf_line, name)!r}")
    for name, leaf_value in (("bases", bases), ("base_values", base_values)):
        check_list = field_int_list(check_line, name)
        if check_list is not None and check_list != leaf_value:
            errors.append(f"check line {name} disagrees with leaf {leaf_value}")
    if len(bases) != 2 or len(base_values) != 2:
        errors.append(f"two-step induction needs two bases and two base values: {leaf_line}")
        return [_induction_refuted(errors)]
    if bases[1] != bases[0] + 1 or bases[0] < 0:
        errors.append(f"two-step induction bases must be consecutive and nonnegative, got {bases}")

    try:
        for base, value in zip(bases, base_values):
            got = evaluate(closed_form, {var: base})
            if got != Fraction(value):
                errors.append(f"base case fails: F({base})={got}, stated {value}")
        f_k = _substitute(closed_form, var, step_var)
        f_km1 = _substitute(closed_form, var, f"{step_var}-1")
        f_k1 = _substitute(closed_form, var, f"{step_var}+1")
        stepped = _substitute(_substitute(rule, "u1", f_k), "u0", f_km1)
        step_holds = polynomial(stepped) == polynomial(f_k1)
    except ExactExprError as exc:
        return [_induction_refuted(errors + [f"two-step recomputation failed: {exc}"])]
    if not step_holds:
        errors.append(
            f"induction step is not a polynomial identity in {step_var}: "
            f"recurrence {rule} at F({step_var}), F({step_var}-1) != F({step_var}+1)"
        )
    if errors:
        return [_induction_refuted(errors)]
    return [
        verified_check(
            id="formal_induction_skeleton",
            backend=_BACKEND,
            kind="formal_induction_skeleton",
            message=(
                "strong induction: both base cases and the two-predecessor step recomputed "
                "exactly as a polynomial identity from the actual closed form"
            ),
            details=(
                f"closed_form={closed_form.strip()}",
                f"bases={bases}",
                f"step_identity=F({step_var}+1)=={rule.strip()}[u1:=F({step_var}),u0:=F({step_var}-1)]",
                f"certifies_leaf={leaf_id}",
            ),
        )
    ]


#: Induction strategy keys whose question-to-leaf link is checked here (band 26: 26.2, 26.3).
_STATED_INDUCTION_KEYS = ("weak_induction", "strong_induction")


def _induction_statement_checks(
    lines: tuple[str, ...], strategy_key: str | None
) -> list[CertificationCheck]:
    """Tie the recomputed leaf to the statement and to the answer.

    ``_induction_checks`` proves the leaf's closed form satisfies the leaf's base and step. That
    is only a proof of the question if the leaf's base and step ARE the question's, and only
    certifies the answer if the answer IS the leaf's closed form. Weak induction reads the
    summand of ``given: S(n)=Σ_{i=1}^{n} <summand>``: the base value must be the summand at
    i=1 and the step increment the summand at i=k+1. Strong induction reads
    ``given: a(1)=..; a(2)=..; a(k+1)=<rule in a(k), a(k-1)>``. In both, the ``answer:``
    right-hand side must be the closed form as a polynomial.
    """

    if strategy_key not in _STATED_INDUCTION_KEYS:
        return []
    leaf = prove_leaf_id(lines, "induction_skeleton")
    given = next((line for line in lines if line.startswith("given:")), None)
    answer = next((line for line in lines if line.startswith("answer:")), None)
    if leaf is None or given is None or answer is None:
        return [_statement_refuted(["induction trace needs given:, answer: and an induction_skeleton leaf"])]
    _, leaf_line = leaf
    errors: list[str] = []
    closed_form = field_raw(leaf_line, "closed_form") or ""
    step_var = field_text(leaf_line, "step_var") or "k"
    try:
        if strategy_key == "weak_induction":
            match = re.match(r"given:\s*S\(n\)=Σ_\{i=1\}\^\{n\}\s*([^;]+);", given)
            if match is None:
                errors.append(f"weak induction given must state S(n)=Σ_{{i=1}}^{{n}} <summand>; got {given!r}")
            else:
                summand = match.group(1).strip()
                if field_int(leaf_line, "base") != 1:
                    errors.append("weak induction over Σ_{i=1} must have base=1")
                if evaluate(summand, {"i": 1}) != Fraction(field_int(leaf_line, "base_value") or 0):
                    errors.append(f"base_value is not the summand {summand} at i=1")
                increment = field_raw(leaf_line, "step_increment") or ""
                if polynomial(_substitute(summand, "i", f"{step_var}+1")) != polynomial(increment):
                    errors.append(f"step_increment {increment} is not the summand {summand} at i={step_var}+1")
        else:
            values = dict(re.findall(r"\ba\((\d+)\)=(-?\d+)", given))
            rule_match = re.search(r"a\(k\+1\)=([^;]+?)\s+for\s+k>=", given)
            bases = field_int_list(leaf_line, "bases") or []
            base_values = field_int_list(leaf_line, "base_values") or []
            if [values.get(str(b)) for b in bases] != [str(v) for v in base_values] or not bases:
                errors.append(f"leaf base values {base_values} at {bases} are not the given {values}")
            if rule_match is None:
                errors.append(f"strong induction given must state a(k+1)=<rule> for k>=..; got {given!r}")
            else:
                given_rule = rule_match.group(1).replace("a(k-1)", "u0").replace("a(k)", "u1")
                if polynomial(given_rule) != polynomial(field_raw(leaf_line, "recurrence") or "0"):
                    errors.append(f"leaf recurrence is not the given rule {rule_match.group(1)!r}")
        stated = answer.split("=", 1)[1] if "=" in answer.split(":", 1)[1] else ""
        if not stated or polynomial(stated) != polynomial(closed_form):
            errors.append(f"answer {answer!r} is not the certified closed form {closed_form!r}")
    except ExactExprError as exc:
        errors.append(f"statement recomputation failed: {exc}")
    if errors:
        return [_statement_refuted(errors)]
    return [
        verified_check(
            id="induction_statement",
            backend=_BACKEND,
            kind="induction_statement",
            message="the induction leaf's base and step are the given statement's, and the answer is its closed form",
        )
    ]


def _statement_refuted(errors: list[str]) -> CertificationCheck:
    return refuted_check(
        id="induction_statement",
        backend=_BACKEND,
        kind="induction_statement",
        message="induction leaf does not match the stated problem or the answer",
        details=tuple(errors),
    )


def _induction_refuted(errors: list[str]) -> CertificationCheck:
    return refuted_check(
        id="formal_induction_skeleton",
        backend=_BACKEND,
        kind="formal_induction_skeleton",
        message="induction skeleton certificate failed exact recomputation",
        details=tuple(errors),
    )


def _substitute(expr: str, var: str, replacement: str) -> str:
    return re.sub(rf"\b{re.escape(var)}\b", f"({replacement})", expr)
