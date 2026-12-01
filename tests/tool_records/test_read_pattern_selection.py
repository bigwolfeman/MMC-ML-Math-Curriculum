"""A `read:` line is selected only for a guess the comparator can read.

Regression (L6B, 2026-09-27): `lane_spec._pattern_rx` stripped the spaces
around each literal piece of a pattern, so `x = $0, $1` was selected for the
guess `x = 1,000` (captures ` 1`, `000`), and the comparator, which keeps the
spaces, then refused the read. Both now use `comparator.read_pattern_regex`.
"""
import re

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import lane_spec as LS

LANE = """stage: 9.9
lane: demo
tool: python
type: tuple
read: x = $0, $1 => ($0, $1)
read: x = $0 => $0
---
print(1)"""


def _lane():
    return LS.parse_lane("unit", 1, LANE)


def test_spaced_pattern_is_not_selected_for_a_thousands_separator():
    assert LS.read_for(_lane(), "x = 1,000") == "x = $0 => $0"


def test_spaced_pattern_is_selected_for_two_values():
    assert LS.read_for(_lane(), "x = 1, 2") == "x = $0, $1 => ($0, $1)"


def test_selection_and_comparator_agree_on_every_probe():
    probes = ["x = 1,000", "x = 1, 2", "x = −3, 4", "x =1, 2", "x = 1,  2", "y = 1, 2"]
    for pat in ("x = $0, $1", "x = $0"):
        rx, _ = C.read_pattern_regex(pat)
        for g in probes:
            folded = C.fold_dashes(g).strip()
            assert bool(LS._pattern_rx(pat).fullmatch(folded)) == bool(re.match(rx, folded)), (pat, g)


def test_a_repeated_capture_is_a_backreference():
    rx, caps = C.read_pattern_regex("$0 to $0")
    assert caps == {"0"}
    assert re.match(rx, "5 to 5") and not re.match(rx, "5 to 6")
