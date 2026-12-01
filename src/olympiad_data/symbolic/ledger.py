"""Step ledger — the engine's PRIMARY output type.

A :class:`Ledger` is an ordered list of ``(op, payload)`` pairs whose ops are
exactly the trace-DSL verbs (``route``, ``eval``, ``rw``, ``sub``, ``gate``,
``case``, ``use``, ``check``, ``answer``).  A builder drives it into
:class:`olympiad_data.generators.trace_dsl.Trace` via :meth:`emit_into`, or
reads the pairs directly.

The final value of any engine operation is a by-product of its ledger: every
``*_ledger`` function in this package returns ``(result_expr, ledger)`` and
the ledger lines are the derivation, one transformation per line.

Budget control: traces live under a 512-token ceiling with RIGHT-side
truncation (an overlong derivation eats the answer block), so the ledger
exposes cheap proxies — :attr:`line_count` and :meth:`char_len` — and a
:meth:`fits` guard.  The authoritative token budget is enforced at the
generator/shard layer; these proxies exist so a caller can reject an instance
BEFORE emitting it.
"""

from __future__ import annotations

from typing import Iterable, Iterator


class LedgerError(ValueError):
    """An engine operation could not produce a derivation."""


class Ledger:
    __slots__ = ("steps",)

    def __init__(self, steps: Iterable[tuple[str, str]] = ()) -> None:
        self.steps: list[tuple[str, str]] = list(steps)

    # -- append helpers (one line per call, chainable) ----------------------

    def add(self, op: str, payload: str) -> "Ledger":
        self.steps.append((op, payload))
        return self

    def route(self, tactic: str) -> "Ledger":
        return self.add("route", tactic)

    def eval(self, payload: str) -> "Ledger":
        return self.add("eval", payload)

    def rw(self, payload: str) -> "Ledger":
        return self.add("rw", payload)

    def sub(self, payload: str) -> "Ledger":
        return self.add("sub", payload)

    def gate(self, payload: str) -> "Ledger":
        return self.add("gate", payload)

    def case(self, payload: str) -> "Ledger":
        return self.add("case", payload)

    def use(self, payload: str) -> "Ledger":
        return self.add("use", payload)

    def check(self, payload: str) -> "Ledger":
        return self.add("check", payload)

    def answer(self, payload: str) -> "Ledger":
        return self.add("answer", payload)

    def extend(self, other: "Ledger") -> "Ledger":
        self.steps.extend(other.steps)
        return self

    # -- budget proxies -----------------------------------------------------

    @property
    def line_count(self) -> int:
        return len(self.steps)

    def char_len(self) -> int:
        return sum(len(op) + len(payload) + 2 for op, payload in self.steps)

    def fits(self, max_lines: int = 10, max_chars: int = 700) -> bool:
        """Cheap pre-flight: True when the ledger plausibly fits a trace.

        ``max_chars`` defaults to ~700 because the shipped traces average
        just under 2 chars/token on this tokenizer and the training target
        is ~380 tokens; this is a PROXY — the shard layer's tokenizer count
        is authoritative."""
        return self.line_count <= max_lines and self.char_len() <= max_chars

    # -- consumption --------------------------------------------------------

    def __iter__(self) -> Iterator[tuple[str, str]]:
        return iter(self.steps)

    def emit_into(self, trace):
        """Drive every step into a ``trace_dsl.Trace`` builder (returns it)."""
        for op, payload in self.steps:
            trace.atom(op, payload)
        return trace

    def render(self) -> str:
        """Debug/test view: one ``op: payload`` line per step."""
        return "\n".join(f"{op}: {payload}" for op, payload in self.steps)

    def __repr__(self) -> str:  # pragma: no cover
        return f"Ledger({self.steps!r})"
