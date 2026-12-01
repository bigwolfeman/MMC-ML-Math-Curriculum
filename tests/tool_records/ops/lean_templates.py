"""The family with the pre-migration template lanes in place of their Lean op lanes.

The builder, recipe and check tests compare an op's output with the fill of the
kernel-checked template lane it replaces. Each Lean migration pins the lanes it
turned into op lanes in one `fixtures/lean_template_lanes_<bands>.md` (T-606,
S3-LQ: bands 24-27; T-604, W-GEO: bands 9-11 and 13), and every such file is put
back here, for the tests only.
"""
from __future__ import annotations

from pathlib import Path

from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.family import fenced_blocks

FIXTURES = tuple(sorted((Path(__file__).parent / "fixtures").glob("lean_template_lanes_*.md")))


def family():
    fam = F.load_family()
    if not FIXTURES:
        raise AssertionError("no fixtures/lean_template_lanes_*.md")
    for fixture in FIXTURES:
        pinned = 0
        for b in fenced_blocks(fixture):
            if b.info != "lane":
                continue
            lane = LS.parse_lane(fixture, b.line, b.text)
            if lane.errors:
                raise F.FamilyError(f"{fixture}:{b.line}: {lane.errors}")
            for key in lane.keys:
                live = fam.blocks[key]["lean"]
                if not live.is_op_lane:
                    raise AssertionError(f"{key}: the family lane is a template again; drop it from {fixture.name}")
                fam.blocks[key]["lean"] = lane
                pinned += 1
        if pinned == 0:
            raise AssertionError(f"{fixture} holds no lane block")
    return fam
