#!/usr/bin/env python3
"""Adversarial anti-poison audit of the stage 71-84 breadth verified_goal ops.

This is a MECHANICAL audit, not a re-run of the unit tests. It reuses the exact
payloads the test suite blesses (by recording every ``assert_certifies`` /
``assert_refutes`` call the tests make) and then asks two questions the
hand-written negative tests cannot answer exhaustively:

1. COVERAGE — every op in the live merged dispatch table (``_breadth_ops()``)
   must appear in at least one positive (certifying) payload AND at least one
   negative (refuting) payload. An op with no refuting test has an untested
   fail-closed path; an op with no positive test is dead.

2. PER-FIELD INERTNESS — for every blessed positive payload, mutate each int /
   bool leaf field one at a time and re-run the REAL ``build_certification_report``.
   A field whose mutation NEVER flips accepted->REFUTED (across all payloads that
   contain it) is either cosmetic or an UNCHECKED POISON SURFACE: a value a
   generator could emit wrong without the oracle noticing. Those are the fields
   to inspect by hand.

Exit 0 iff: no coverage gap, and every op has at least one live (mutation-
refutable) field. Inert fields are reported as WARN (need human judgement:
load-bearing vs cosmetic), not an automatic failure.
"""
from __future__ import annotations

import copy
import sys

import os  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{REPO}/src")
sys.path.insert(0, f"{REPO}/tests/certification")

import _breadth_payload_fixture as fix  # noqa: E402
from olympiad_data.certification import build_certification_report  # noqa: E402
from olympiad_data.certification.oracles import verified_goal as vg  # noqa: E402

TEST_MODULES = [
    "test_stage71_72_analysis_verified_goal",
    "test_stage73_complex_verified_goal",
    "test_stage74_75_discrete_verified_goal",
    "test_stage76_77_dynamics_verified_goal",
    "test_stage78_80_information_verified_goal",
    "test_stage81_82_structure_verified_goal",
    "test_stage83_84_synthesis_verified_goal",
    # 27 + 58-62 are the older band; include for completeness of the shared surface.
    "test_stage27_geometry_verified_goal",
    "test_stage58_62_verified_goal_oracle",
]

# ---------------------------------------------------------------------------
# 1. Record the blessed payloads by monkeypatching the fixture helpers.
# ---------------------------------------------------------------------------
_POS: list[tuple[list, str, str]] = []
_NEG: list[tuple[list, str, str]] = []
_orig_cert = fix.assert_certifies
_orig_ref = fix.assert_refutes
_bless_errors: list[str] = []


def _rec_cert(checks, *, stage, check_id):
    _POS.append((copy.deepcopy(checks), stage, check_id))
    return _orig_cert(checks, stage=stage, check_id=check_id)


def _rec_ref(checks, *, stage, check_id):
    _NEG.append((copy.deepcopy(checks), stage, check_id))
    return _orig_ref(checks, stage=stage, check_id=check_id)


fix.assert_certifies = _rec_cert
fix.assert_refutes = _rec_ref


def _run_tests() -> None:
    import importlib

    for mod_name in TEST_MODULES:
        try:
            mod = importlib.import_module(mod_name)
        except Exception as exc:  # noqa: BLE001
            _bless_errors.append(f"import {mod_name}: {type(exc).__name__}: {exc}")
            continue
        for attr in dir(mod):
            if not attr.startswith("test_"):
                continue
            fn = getattr(mod, attr)
            if not callable(fn):
                continue
            try:
                fn()
            except Exception as exc:  # noqa: BLE001
                _bless_errors.append(f"{mod_name}.{attr}: {type(exc).__name__}: {exc}")


# ---------------------------------------------------------------------------
# 2. Helpers: certify a payload; enumerate + mutate leaf fields.
# ---------------------------------------------------------------------------
def _refutes(checks, stage, check_id) -> bool:
    problem = fix.breadth_problem(checks, stage=stage, check_id=check_id)
    report = build_certification_report(problem, required_level="C2", use_z3=False)
    return not report.accepted


def _ops_in(checks) -> set[str]:
    ops: set[str] = set()

    def walk(node):
        if isinstance(node, dict):
            op = node.get("op")
            if isinstance(op, str):
                ops.add(op)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    for check in checks:
        walk(check)
    return ops


def _leaf_paths(node, prefix=()):
    """Yield (path, value) for every int / bool leaf. Path list indices -> '#'."""
    if isinstance(node, bool):
        yield prefix, node
    elif isinstance(node, int):
        yield prefix, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from _leaf_paths(value, prefix + (str(key),))
    elif isinstance(node, list):
        for item in node:
            yield from _leaf_paths(item, prefix + ("#",))


def _set_at(root, concrete_path, new_value):
    """Set a value following a concrete path of dict keys / list indices."""
    node = root
    for step in concrete_path[:-1]:
        node = node[step]
    node[concrete_path[-1]] = new_value


def _concrete_leaf_positions(node, prefix=()):
    """Yield (concrete_path, norm_path, value) for every int/bool leaf.
    concrete_path uses real list indices; norm_path uses '#'."""
    if isinstance(node, bool):
        yield prefix, tuple("#" if isinstance(p, int) else p for p in prefix), node
    elif isinstance(node, int):
        yield prefix, tuple("#" if isinstance(p, int) else p for p in prefix), node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from _concrete_leaf_positions(value, prefix + (key,))
    elif isinstance(node, list):
        for index, item in enumerate(node):
            yield from _concrete_leaf_positions(item, prefix + (index,))


def _mutations(value):
    if isinstance(value, bool):
        return [not value]
    return [value + 1, -value - 1]


# Fields whose single-field mutation never flips accepted->REFUTED, VETTED by
# hand as benign (not an unchecked poison surface). A NEW inert field not on this
# list fails the audit — that is the regression gate. Rationale per entry:
_INERT_ALLOWLIST: dict[tuple[str, str], str] = {
    ("bound_pair", "strict_hi"):
        "relaxing bool: terms lie strictly below hi, so < and <= both hold; the "
        "strict direction is refuted by a boundary term in the negative tests",
    ("limit_witness_linear_frac", "tight"):
        "relaxing bool: tight=False drops the N-1 tightness constraint; the "
        "tight=True direction is refuted by test_limit_witness_refutes_non_tight_witness",
    ("error_propagation_first_order", "rel_undefined"):
        "both settings satisfiable when sibling f_at_x/rel_bound align; the op DOES "
        "require f_at_x==0 when True, so a mislabel with f(x)!=0 refutes",
    ("sup_inf_attain", "lo_num"):
        "attainment depends on the closure flag, not the endpoint value; the "
        "endpoint number is pinned by the payload surface-binding rule, not this claim",
    ("open_set_count_invariant", "opens_y.#.#"):
        "by-design scope: certifies ONLY the |T_X|=|T_Y| count invariant; open-set "
        "ELEMENTS are surface context, not part of the certified claim (see docstring)",
}


# ---------------------------------------------------------------------------
# 3. Run.
# ---------------------------------------------------------------------------
def main() -> int:
    _run_tests()

    all_ops = set(vg._breadth_ops().keys())  # the live 98
    pos_ops: set[str] = set()
    neg_ops: set[str] = set()
    for checks, _s, _c in _POS:
        pos_ops |= _ops_in(checks)
    for checks, _s, _c in _NEG:
        neg_ops |= _ops_in(checks)

    print(f"[recorded] {len(_POS)} positive payloads, {len(_NEG)} negative payloads")
    print(f"[dispatch] {len(all_ops)} live breadth ops")
    if _bless_errors:
        print(f"\n[!] {len(_bless_errors)} test bodies raised while recording:")
        for err in _bless_errors:
            print(f"    {err}")

    # --- coverage ---
    no_pos = sorted(all_ops - pos_ops)
    no_neg = sorted(all_ops - neg_ops)
    print(f"\n=== COVERAGE ===")
    print(f"ops with NO positive (certifying) payload: {no_pos or 'none'}")
    print(f"ops with NO negative (refuting)   payload: {no_neg or 'none'}")

    # --- baseline sanity + mutation sweep ---
    # per normalized (op, field) -> {'seen': int, 'live': bool}
    field_stats: dict[tuple[str, tuple], dict] = {}
    op_has_live: dict[str, bool] = {op: False for op in pos_ops}
    baseline_fail: list[str] = []

    for checks, stage, check_id in _POS:
        # baseline MUST certify
        if _refutes(checks, stage, check_id):
            baseline_fail.append(f"stage={stage} ops={sorted(_ops_in(checks))} blessed-positive but REFUTES")
            continue
        # which op does each check carry? attribute mutated leaf to its check's op
        for c_index, check in enumerate(checks):
            if not isinstance(check, dict):
                continue
            op = check.get("op")
            if not isinstance(op, str):
                continue
            for concrete, norm, value in _concrete_leaf_positions(check):
                if norm and norm[-1] == "op":  # never mutate the dispatch key itself
                    continue
                key = (op, norm)
                stat = field_stats.setdefault(key, {"seen": 0, "live": False})
                stat["seen"] += 1
                for mutated_value in _mutations(value):
                    trial = copy.deepcopy(checks)
                    _set_at(trial[c_index], concrete, mutated_value)
                    if _refutes(trial, stage, check_id):
                        stat["live"] = True
                        op_has_live[op] = True
                        break

    print(f"\n=== BASELINE ===")
    if baseline_fail:
        for fail in baseline_fail:
            print(f"[FAIL] {fail}")
    else:
        print(f"all {len(_POS)} blessed-positive payloads certify at C2 (harness agrees with suite)")

    # --- dead ops: certify but no mutation breaks them ---
    dead_ops = sorted(op for op in pos_ops if not op_has_live.get(op, False))
    print(f"\n=== TAUTOLOGY CHECK (op-level) ===")
    print(f"ops that certify but NO single-field mutation refutes: {dead_ops or 'none'}")

    # --- inert fields: seen but never live ---
    inert = sorted(
        (op, ".".join(field)) for (op, field), stat in field_stats.items()
        if not stat["live"]
    )
    vetted = [(op, f) for op, f in inert if (op, f) in _INERT_ALLOWLIST]
    unexpected = [(op, f) for op, f in inert if (op, f) not in _INERT_ALLOWLIST]
    print(f"\n=== INERT FIELDS ===")
    print(f"vetted-benign (allowlisted, with rationale):")
    if not vetted:
        print("  none")
    for op, field in vetted:
        print(f"  OK   {op}.{field} — {_INERT_ALLOWLIST[(op, field)]}")
    print(f"UNEXPECTED inert fields (NOT vetted — potential unchecked poison surface):")
    if not unexpected:
        print("  none — every non-allowlisted field is load-bearing")
    for op, field in unexpected:
        print(f"  FAIL {op}.{field}")

    # --- verdict ---
    hard_fail = bool(no_pos or no_neg or baseline_fail or dead_ops or _bless_errors or unexpected)
    print(f"\nRESULT:", "FAIL — see coverage/baseline/tautology above" if hard_fail
          else "PASS (full coverage, every op mutation-refutable); inert fields are WARN-level")
    return 1 if hard_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
