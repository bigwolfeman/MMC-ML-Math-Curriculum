"""Bucket every registered stage by whether it has tool records, and why not.

Sources: the stage registry, the family files' coverage rows
(`stage | lane | tool | status | note`), and the production pool
data/tool_pool/smollm2_v2_2 (admitted/<stage>.jsonl, rejects.jsonl).
Writes coverage.csv and prints the bucket table.
"""
import collections, csv, glob, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "src"))
import olympiad_data.generators  # noqa: F401,E402
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS, SIBLING_STAGE_IDS  # noqa: E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402
from olympiad_data.curriculum.breadth_siblings import HELD_SIBLINGS  # noqa: E402

POOL = ROOT / "data/tool_pool/smollm2_v2_2"
OUT = Path(sys.argv[1])

stages = sorted((s for s in SUBSTAGE_CONFIGS if s.replace(".", "").isdigit()),
                key=lambda s: tuple(int(x) for x in s.split(".")))
held = set(HELD_SIBLINGS)

rows = collections.defaultdict(list)  # stage -> [(lane, tool, status, note, file)]
row_re = re.compile(r"^(\d+\.\d+(?:\.\d+)?) \| ([^|]+?) \| ([a-z]+) \| (record|beside|none) \|?(.*)$")
for f in glob.glob(str(ROOT / "docs/specs/02-track-b-curriculum-and-rl/traces/**/*.md"), recursive=True):
    for line in open(f):
        m = row_re.match(line.rstrip("\n"))
        if m:
            st, lane, tool, status, note = (x.strip() for x in m.groups())
            rows[st].append((lane, tool, status, note.strip(" |"), Path(f).name))

admitted = collections.Counter()
for f in POOL.glob("admitted/*.jsonl"):
    admitted[f.stem] = sum(1 for _ in open(f))
codes = collections.defaultdict(collections.Counter)
for line in open(POOL / "rejects.jsonl"):
    r = json.loads(line)
    codes[r["stage"]][r["code"]] += 1


def bucket(st):
    band = int(st.split(".")[0])
    if band == 57:
        return "retired (band 57, maintainer 2026-07-19)"
    if band == 85:
        return "retired (band 85 IR bridge, maintainer 2026-08-21)"
    if st in held:
        return "held sibling"
    if admitted[st]:
        return "has tool records"
    r = rows.get(st)
    if not r:
        return "never attempted"
    statuses = {x[2] for x in r}
    if statuses == {"beside"}:
        return "tried: all lanes beside (old stage defective, sibling needed)"
    if statuses == {"none"}:
        return "tried: all lanes none (not statable as designed)"
    if "record" in statuses:
        return "tried: record lanes but 0 admitted"
    return "tried: mix of beside and none"


out = []
for st in stages:
    band = int(st.split(".")[0])
    gens = list(GeneratorRegistry.for_stage(st, instantiate=False))
    r = rows.get(st, [])
    out.append({
        "stage": st, "band": band, "sibling": st in SIBLING_STAGE_IDS,
        "generators": ";".join(gens), "bucket": bucket(st),
        "admitted": admitted[st],
        "lanes": ";".join(f"{x[0]}:{x[1]}:{x[2]}" for x in r),
        "notes": " || ".join(x[3] for x in r if x[3] and x[2] != "record")[:600],
        "reject_codes": json.dumps(dict(codes.get(st, {}))),
        "family_file": ";".join(sorted({x[4] for x in r})),
    })

with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

tab = collections.Counter((o["bucket"], o["sibling"]) for o in out)
print(f"{'bucket':70} old  sib")
for b in sorted({k[0] for k in tab}, key=lambda b: -sum(tab[(b, s)] for s in (False, True))):
    print(f"{b:70} {tab[(b, False)]:4} {tab[(b, True)]:4}")
print("total", len(out))
never = collections.Counter(o["band"] for o in out if o["bucket"] == "never attempted")
print("never attempted by band:", dict(sorted(never.items())))
