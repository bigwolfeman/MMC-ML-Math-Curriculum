"""The `proof:` drafting tool: numbers equal to a slot or hole in every
exemplar become that slot, a number that varies without a slot is refused
(a computed constant needs `{= expr}`), and a shared constant stays literal."""
from __future__ import annotations

from dataclasses import dataclass

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records import lean_proofs as P

from lane_fixtures import CRT_LANE


@dataclass
class FakeLeanExemplar:
    body: str
    question: str
    header: dict
    guess: str = "x"
    path: str = "test"
    line: int = 1


def ex(a, r, b, s, R, M, tactic):
    sig = f"theorem t : (∀ x : ℕ, x % {a} = {r} ∧ x % {b} = {s} ↔ x % {M} = {R}) ∧ {R} < {M} := by"
    q = f"Analyze the non-coprime CRT system $x\\equiv {r}\\pmod{{{a}}}$, $x\\equiv {s}\\pmod{{{b}}}$."
    return FakeLeanExemplar("import Mathlib\n" + sig + "\n" + tactic, q, {"kind": "value"}, guess=f"{R} mod {M}")


def test_derivation_generalizes_slots_and_holes():
    lane = LS.parse_lane("t", 1, CRT_LANE)
    ok = P.derive(lane, [ex(10, 6, 15, 1, 16, 30, "  have h := Nat.mod_lt 16 (by norm_num : 0 < 30)\n  omega"),
                         ex(4, 1, 6, 3, 9, 12, "  have h := Nat.mod_lt 9 (by norm_num : 0 < 12)\n  omega")])
    # `Nat.mod_lt ?(1)`: an argument position takes the parenthesizing slot (STYLE §5.2)
    assert ok.proofs[("(value)", 0)] == ["  have h := Nat.mod_lt ?(1) (by norm_num : 0 < ?2)", "  omega"]
    assert P.proof_key_lines(ok, lane)[:2] == ["proof: (value) => have h := Nat.mod_lt ?(1) (by norm_num : 0 < ?2)",
                                               "proof: (value) => omega"]


def test_computed_constant_is_refused():
    lane = LS.parse_lane("t", 1, CRT_LANE)
    bad = P.derive(lane, [ex(10, 6, 15, 1, 16, 30, "  exact ⟨7, by omega⟩"), ex(4, 1, 6, 3, 9, 12, "  exact ⟨5, by omega⟩")])
    assert ("(value)", 0) not in bad.proofs and "computed constant" in bad.failed[("(value)", 0)]
