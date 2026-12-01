#!/usr/bin/env bash
# Final gate after Step 5 (docs/specs/01-code-cleanup.md §2.3, as amended A16).
#
# The raw pattern in §2.3 over-matches: `discriminator` is also an ordinary
# English word the curriculum content uses ("the fact that tells two cases
# apart"), and three files must keep a retired name on purpose. A16 records the
# reasoning; this script encodes it.
#
# Deleted code, matched by identifier rather than by word:
PATTERN='titans_core\|titanmac\|titans_jepa\|mulberry\|morpheus\|professor_forcing\|ProfessorForcing\|ProfessorForcingDiscriminator\|discriminator_state_dict\|disc_optimizer\|create_discriminator\|training\.discriminator\|from \.discriminator\|lagrangian\|snell_optimizer\|trust_optimizer\|deep_nested\|dmgd\|train_diffusion'

# Files allowed to name a retired thing, each for a stated reason (A16):
#   migrate_checkpoint_trainer_config.py - the one place the old class path lives
#   train_olympiad.py                    - load_config rejects a `professor_forcing:` block by name
#   test_config.py                       - asserts that rejection fires
#   test_hydra_stage1_runtime.py         - asserts `no_professor_forcing` is gone
#   test_morph_seed.py                   - asserts titanmac attrs and kwargs are gone
ALLOW='^scripts/migrate_checkpoint_trainer_config\.py:\|^src/train_olympiad\.py:\|^tests/training/shared/test_config\.py:\|^tests/training/test_hydra_stage1_runtime\.py:\|^tests/models/test_morph_seed\.py:'

set -u
cd "$(git rev-parse --show-toplevel)"
mkdir -p /tmp/claude-1000

grep -rn "$PATTERN" src tests configs scripts --include='*.py' --include='*.yaml' --include='*.sh' \
  | grep -v "$ALLOW" > /tmp/claude-1000/final-grep.txt
n=$(wc -l < /tmp/claude-1000/final-grep.txt)
if [ "$n" -eq 0 ]; then
  echo "G-final-grep: 0 hits outside the A16 allowlist: PASS"
else
  echo "G-final-grep: $n hits outside the A16 allowlist: FAILED"
  cat /tmp/claude-1000/final-grep.txt
fi

# The allowlist is a promise about WHY each file still matches, so show what it
# hides. A new line here that is not one of the five stated reasons is a defect.
echo "-- allowlisted hits (each must match a reason above)"
grep -rn "$PATTERN" src tests configs scripts --include='*.py' --include='*.yaml' --include='*.sh' \
  | grep "$ALLOW" | sed 's/^/   /'
