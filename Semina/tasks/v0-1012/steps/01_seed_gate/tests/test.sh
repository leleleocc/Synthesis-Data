#!/usr/bin/env bash
set -u
source /tests/helpers.sh

require_file /synthesis/input/target_spec.json
require_handoff 01_seed_gate
S=/synthesis/state/01_seed_gate.json
require_json_keys "$S" \
  seed surface difficulty_carrier fingerprint environment_contract \
  languages domains subdomains tags \
  hard_checks blockers \
  repo_score buildability_score task_potential_score decision
require_json_number_range "$S" repo_score
require_json_number_range "$S" buildability_score
require_json_number_range "$S" task_potential_score

python - "$S" /synthesis/input/target_spec.json <<'PY' || fail "seed gate handoff leaked seed files or a source pin"
import json
import sys
from pathlib import Path

profile = json.loads(Path(sys.argv[1]).read_text())
spec = json.loads(Path(sys.argv[2]).read_text())
if "source_repo" in spec or "source_repo" in profile:
    raise SystemExit("source_repo was removed; the input is a seed package")
seed = spec.get("seed")
if not isinstance(seed, dict) or not isinstance(seed.get("path"), str) or not seed["path"].strip():
    raise SystemExit("target_spec.seed.path is required")
if Path("/synthesis/input/seed").exists():
    raise SystemExit("seed directory must be moved off the shared volume after condensation")
recorded = profile.get("seed")
if not isinstance(recorded, dict):
    raise SystemExit("profile.seed must record content_hash, layout, and trials")
digest = recorded.get("content_hash")
if not isinstance(digest, str) or len(digest) != 64:
    raise SystemExit("profile.seed.content_hash must be a sha256 hex digest")
trials = recorded.get("trials")
if not isinstance(trials, dict) or trials.get("nop") != 0 or trials.get("oracle") != 1:
    raise SystemExit("profile.seed.trials must record nop 0 and oracle 1")
for key in ("surface", "difficulty_carrier", "fingerprint", "environment_contract"):
    if not isinstance(profile.get(key), dict) or not profile[key]:
        raise SystemExit(f"profile.{key} must be a non-empty object")
carrier = profile["difficulty_carrier"]
if not isinstance(carrier.get("interaction"), str) or not carrier["interaction"].strip():
    raise SystemExit("difficulty_carrier.interaction must name the hard interaction, not the repair")
resources = profile.get("environment_contract", {}).get("resources")
caps = {"cpus": 4, "memory_mb": 8192, "storage_mb": 10240}
if not isinstance(resources, dict):
    raise SystemExit("environment_contract.resources must declare cpus, memory_mb, and storage_mb")
for key, cap in caps.items():
    value = resources.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value > cap:
        raise SystemExit(f"environment_contract.resources.{key} must be <= {cap}")
PY

python /opt/terminaltraj/scripts/phase_contract.py validate \
  /synthesis/input/target_spec.json \
  || fail "target_spec.json is invalid"
python /opt/terminaltraj/scripts/phase_contract.py check-seed-gate \
  /synthesis/input/target_spec.json "$S" \
  || fail "seed gate contract failed"

seal_state "$S" /synthesis/state/.integrity/01_seed_gate.sha256
python - "$S" <<'PY' || fail "seed rejected; stopping synthesis"
import json
import sys
from pathlib import Path

raise SystemExit(0 if json.loads(Path(sys.argv[1]).read_text())["decision"] == "accept" else 1)
PY
pass "seed gate is present and the seed directory is gone"
