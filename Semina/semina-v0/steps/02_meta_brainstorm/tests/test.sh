#!/usr/bin/env bash
set -u
source /tests/helpers.sh

verify_state_seal /synthesis/state/01_seed_gate.json \
  /synthesis/state/.integrity/01_seed_gate.sha256
require_handoff 02_meta_brainstorm
S=/synthesis/state/02_meta_brainstorm.json
require_json_keys "$S" brainstorm_count selected
if [ -e /synthesis/output/environment ]; then
  fail "phase 02 must not write a shared base environment"
fi
python /opt/terminaltraj/scripts/phase_contract.py check-meta-brainstorm \
  /synthesis/input/target_spec.json \
  /synthesis/state/01_seed_gate.json \
  "$S" \
  || fail "meta-task brainstorm is outside the seed surface or the candidate budget"
seal_state "$S" /synthesis/state/.integrity/02_meta_brainstorm.sha256
pass "meta-tasks are distinct from the seed surface"
