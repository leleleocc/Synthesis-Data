#!/usr/bin/env bash
set -u
source /tests/helpers.sh
verify_state_seal /synthesis/state/01_seed_gate.json \
  /synthesis/state/.integrity/01_seed_gate.sha256
verify_state_seal /synthesis/state/02_meta_brainstorm.json \
  /synthesis/state/.integrity/02_meta_brainstorm.sha256
require_handoff 03_semina_plan
S=/synthesis/state/03_semina_plan.json
require_json_keys "$S" difficulty global slots
python /opt/terminaltraj/scripts/phase_contract.py check-semina-plan \
  /synthesis/input/target_spec.json "$S" /synthesis/state/02_meta_brainstorm.json \
  || fail "semina plan is outside target_spec or the selected meta-tasks"
seal_state "$S" /synthesis/state/.integrity/03_semina_plan.sha256
pass "semina plan has grounded, diverse slots"
