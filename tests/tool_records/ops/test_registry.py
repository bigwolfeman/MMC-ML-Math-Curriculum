"""The op registry (Spec 03 §3.3, T-241): lookup, the register decorator,
and the argument check, each failure a named error with its reject code."""
from __future__ import annotations

import pytest

from olympiad_data.tool_records.ops import compile as OC  # noqa: F401  registers the seed ops
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops.printer import parse_type as T


def test_the_seed_ops_are_registered_with_the_spec_fields():
    names = {op.name for op in R.all_ops()}
    assert {"expand", "solve_for", "set_ops"} <= names
    for name in ("expand", "solve_for", "set_ops"):
        op = R.lookup(name)
        assert op.python_emitters and op.params and op.comparator and op.why
        assert op.parity is not None and op.reference is not None
        assert all(w in op.why for w in op.words)


def test_unknown_op_is_a_named_error():
    with pytest.raises(R.UnknownOp) as exc:
        R.lookup("expnad")
    assert exc.value.code == "unknown_op" and "expand" in exc.value.detail


def test_wrong_arity_is_a_named_error():
    op = R.lookup("expand")
    with pytest.raises(R.ArityError) as exc:
        op.check_args((T("Expr"), T("Expr")))
    assert exc.value.code == "op_arity"
    with pytest.raises(R.ArityError):
        R.lookup("solve_for").check_args((T("Eq"),))


@pytest.mark.parametrize("name,types", [
    ("expand", ("Eq",)),                       # an equation is no expression to expand
    ("solve_for", ("Expr", "Symbol")),         # solve_for takes an Eq
    ("solve_for", ("Eq", "Set[Int]")),         # the unknown is a letter or a span (T-602: a one-letter span is
                                               # typed Expr; `equations._target` refuses any other span, test_w56_ops)
    ("set_ops", ("Structure[Dict[Str, Int]]", "Structure[Set[Str]]")),  # a map is no set
])
def test_wrong_argument_type_is_a_named_error(name, types):
    with pytest.raises(R.ArgumentTypeError) as exc:
        R.lookup(name).check_args(tuple(T(t) for t in types))
    assert exc.value.code == "op_arg_type"


def test_accepted_argument_types_pass():
    R.lookup("expand").check_args((T("Symbol"),))
    R.lookup("expand").check_args((T("Int"),))
    R.lookup("solve_for").check_args((T("Eq"), T("Symbol")))
    R.lookup("set_ops").check_args((T("Structure[Set[Str]]"), T("Structure[Set[Any]]")))


def test_set_ops_result_type_follows_the_element_type():
    op = R.lookup("set_ops")
    assert str(op.result_of((T("Structure[Set[Str]]"), T("Structure[Set[Any]]")))) == "Tuple[Set[Str], Set[Str], Set[Str]]"
    assert str(op.result_of((T("Structure[Set[Int]]"), T("Structure[Set[Int]]")))) == "Tuple[Set[Int], Set[Int], Set[Int]]"
    with pytest.raises(R.ArgumentTypeError):
        op.result_of((T("Structure[Set[Str]]"), T("Structure[Set[Int]]")))


def _op(name: str, **kw) -> R.Op:
    base = dict(name=name, params=(("e", T("Expr")),), result_type=T("Expr"),
                python_emitters=(R.Emitter("e", lambda e: R.Prog((), e.py)),), comparator="expr",
                why="a test op; asked by `probe`", words=("probe",))
    base.update(kw)
    return R.Op(**base)


def test_register_decorator_binds_the_op_and_refuses_a_second_name():
    try:
        @R.register
        def probe_op() -> R.Op:
            return _op("probe_op")

        assert isinstance(probe_op, R.Op) and R.lookup("probe_op") is probe_op
        with pytest.raises(R.DuplicateOp):
            @R.register
            def again() -> R.Op:
                return _op("probe_op")
    finally:
        R.unregister("probe_op")
    with pytest.raises(R.UnknownOp):
        R.lookup("probe_op")


def test_register_refuses_an_op_without_emitters_or_question_words():
    with pytest.raises(ValueError, match="no emitter"):
        R.register(lambda: _op("probe_empty", python_emitters=()))
    with pytest.raises(ValueError, match="question words"):
        R.register(lambda: _op("probe_words", words=("differentiate",)))
    with pytest.raises(TypeError):
        R.register(lambda: "expand")
    assert "probe_empty" not in {o.name for o in R.all_ops()}
