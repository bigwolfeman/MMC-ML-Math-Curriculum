#!/usr/bin/env bash
# Check a Lean body on the 3070 against the pinned Spec 02 environment.
#
#   scripts/trace_design/lean_check.sh body.lean
#   scripts/trace_design/lean_check.sh --env      # print the remote toolchain identity
#
# body.lean holds exactly what a model writes inside <|tool|>lean. If its
# first non-blank line is an `import`, it runs as written (records carry their
# own imports). Otherwise the pinned header (lean/OlympiadLean/Header.lean) is
# prepended, for scratch exploration only. `#print axioms` is appended for
# every `theorem`/`lemma` name found, so the output shows the axioms verifier
# rule 3 inspects.
#
# The local workstation is busy, so Lean never runs here. On the 3070 at most
# four checks run at once (flock slots); a fifth caller polls all four slots
# until one frees (blocking on one fixed slot starved the other three).
# Each check is capped at 180 s. Exit status is Lean's own (124 on the cap,
# 255 when ssh fails). The last stderr line is `lean_check: lean_ms=<n>`, the
# wall time of `lake env lean` alone (slot waiting and ssh excluded), which
# lint_records.py turns into kernel time (STYLE.md §5.5, REVIEW-1 M-11).
#
# `--env` prints the remote `lean-toolchain`, the sha256 of
# `lake-manifest.json` and the Mathlib revision; lint_records.py salts its
# cache with them, so a toolchain or Mathlib bump re-checks every body.
set -euo pipefail

repo=$(cd "$(dirname "$0")/../.." && pwd)
host=${OLYMPIAD_LEAN_HOST:-lean-host}
remote_proj=/mnt/bigdata/olympiad/lean

if [[ ${1:-} == --env ]]; then
    ssh -o ConnectTimeout=15 "$host" "bash -s" <<EOF
cd $remote_proj
echo "toolchain=\$(cat lean-toolchain)"
echo "manifest_sha256=\$(sha256sum lake-manifest.json | cut -d' ' -f1)"
python3 -c 'import json; print("mathlib=" + [p["rev"] for p in json.load(open("lake-manifest.json"))["packages"] if p["name"] == "mathlib"][0])'
EOF
    exit $?
fi

body=${1:?usage: lean_check.sh body.lean | --env}
[[ -f $body ]] || { echo "no such file: $body" >&2; exit 2; }

tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

if grep -m1 -v '^[[:space:]]*$' "$body" | grep -q '^import '; then
    cat "$body" > "$tmp"
else
    cat "$repo/lean/OlympiadLean/Header.lean" "$body" > "$tmp"
fi
printf '\n' >> "$tmp"
grep -oE '^\s*(theorem|lemma)\s+[^ :({[]+' "$body" | awk '{print $2}' | while read -r name; do
    printf '#print axioms %s\n' "$name" >> "$tmp"
done

remote_file=/tmp/olympiad-lean-check/$(date +%s%N)-$$.lean
ssh -o ConnectTimeout=15 "$host" "mkdir -p /tmp/olympiad-lean-check && cat > $remote_file" < "$tmp"
ssh -o ConnectTimeout=15 "$host" "bash -s" <<EOF
export ELAN_HOME=/mnt/bigdata/lean/elan PATH=/mnt/bigdata/lean/elan/bin:\$PATH
cd $remote_proj
got=0
while [ \$got = 0 ]; do
    for slot in 0 1 2 3; do
        exec 9>/tmp/olympiad-lean-check/slot\$slot.lock
        if flock -n 9; then got=1; break; fi
        exec 9>&-
    done
    [ \$got = 1 ] || sleep 0.\$((RANDOM % 9 + 1))
done
status=0
start=\$(date +%s%N)
timeout 180 lake env lean $remote_file || status=\$?
end=\$(date +%s%N)
rm -f $remote_file
echo "lean_check: lean_ms=\$(( (end - start) / 1000000 ))" >&2
exit \$status
EOF
