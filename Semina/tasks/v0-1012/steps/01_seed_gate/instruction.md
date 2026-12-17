# Phase 01: seed gate

## ROLE

You are phase 01 only. Run from files on disk; do not rely on chat history.
You own `/synthesis/state/01_seed_gate.json` only. You do not own meta-tasks,
plans, candidates, tests, or later state files.

You are the only phase that reads the seed package. Later phases must not be
able to open it.

## BOUNDARIES

- Read the seed only from `/synthesis/input/seed/`, the directory named by
  `seed.path` in `/synthesis/input/target_spec.json`.
- Do not fetch a repository. There is no `source_repo`.
- Do not reuse any seed file. Do not copy `instruction.md`, `environment/`,
  `solution/`, `tests/`, or `task.toml` into `/synthesis/output/`.
- The state handoff must not be created until the seed package validates and
  both trials pass. A missing handoff is the phase failure signal.
- At the start of a retry, remove any stale
  `/synthesis/state/01_seed_gate.json` and its integrity seal before validating,
  so a failed retry cannot reuse a previous success.
- After the handoff is sealed, move the seed directory off the shared volume.
  A later phase that can still open `/synthesis/input/seed/` has failed this
  gate.
- Do not start phase 02+ work in this turn.
- Skills and docs under `/opt/terminaltraj/` are already in the image; they
  are not inputs. Use `docs/taxonomy.md` when classifying domains.

## INPUTS

- `/synthesis/input/target_spec.json`
- `/synthesis/input/seed/` (a qualified Harbor task package)

The target fields describe the generation envelope: difficulty, oracle types,
optional mechanisms, optional deployment dimensions, and candidate budget.
They do not describe the seed. Profile what the seed package actually contains.

## HANDOFF

Hard gate: `/synthesis/state/01_seed_gate.json`. Do not create a skeleton
before the seed package validates.

First confirm the package and both trials:

```bash
rm -f /synthesis/state/01_seed_gate.json \
  /synthesis/state/.integrity/01_seed_gate.sha256
SEED=/synthesis/input/seed
test -f "$SEED/instruction.md"
test -f "$SEED/task.toml"
test -f "$SEED/environment/Dockerfile" -o -f "$SEED/environment/docker-compose.yaml"
test -x "$SEED/solution/solve.sh"
test -x "$SEED/tests/test.sh"
```

Run nop, then oracle, against the seed directory. Use the shared jobs directory
and the same GPU rule as later phases: if the seed `task.toml` sets
`[environment].gpus` above 0, add `-e daytona` and require `DAYTONA_API_KEY`.
A missing key is a failure, not a skip.

```bash
harbor run -a nop -p "$SEED" --jobs-dir "$SIMULA_JOBS_DIR"
harbor run -a oracle -p "$SEED" --jobs-dir "$SIMULA_JOBS_DIR"
```

Nop reward must be `0`. Oracle reward must be `1`. If either trial fails, or
the package layout is incomplete, stop without writing the JSON handoff.

After both trials pass, create the handoff once:

```bash
python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 01_seed_gate
```

Overwrite the skeleton as evidence is collected. Final shape:

```json
{
  "seed": {
    "content_hash": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
    "layout": "single",
    "trials": {"nop": 0, "oracle": 1}
  },
  "surface": {
    "scenario": "cache replica lag after failover",
    "domain": "software",
    "language": "c",
    "deployment": "single",
    "stack": ["redis", "make"]
  },
  "difficulty_carrier": {
    "interaction": "a shallow health check stays green while durable state is still behind",
    "character": "false-shortcut"
  },
  "fingerprint": {
    "entrypoint_files": ["src/server.c"],
    "nouns": ["replica", "ack", "failover"],
    "language": "c",
    "domain": "software",
    "deployment": "single"
  },
  "environment_contract": {
    "deployment_mode": "single",
    "resources": {"cpus": 4, "memory_mb": 8192, "storage_mb": 10240, "gpus": 0},
    "network": {
      "environment": {"network_mode": "public", "allowed_hosts": []},
      "agent": {"network_mode": "public", "allowed_hosts": []},
      "verifier": {"network_mode": "public", "allowed_hosts": []}
    },
    "paths": {
      "workdir": "/workspace",
      "source_dir": "/workspace/app",
      "data_dir": null,
      "results_dir": null
    },
    "entrypoints": ["redis-server"]
  },
  "languages": ["c"],
  "domains": ["software"],
  "subdomains": ["systems"],
  "tags": ["cli"],
  "hard_checks": {
    "package_present": true,
    "nop_failed": true,
    "oracle_passed": true,
    "license_known": true,
    "target_alignment": true
  },
  "blockers": [],
  "repo_score": 0.85,
  "buildability_score": 0.8,
  "task_potential_score": 0.9,
  "decision": "accept"
}
```

`seed.content_hash` is `sha256sum` of the sorted relative paths and file bytes
under the seed directory, excluding `.git`. It replaces a source commit.
`surface` and `difficulty_carrier` are the only description later phases may
use. Do not copy the seed instruction, the defect location, the files
`solve.sh` touched, or any test assertion into this handoff.

`environment_contract` records the resource, network, path, and entrypoint
envelope phase 04 must respect when it writes a new environment. It is not a
base image and it does not name seed files.

## WORK

### Step 01: validate the seed package

Confirm `instruction.md`, `task.toml`, `environment/Dockerfile` or compose,
an executable `solution/solve.sh`, and an executable `tests/test.sh`. Run nop
then oracle. Stop without a handoff if either reward is wrong.

### Step 02: condense

Write `surface` from what the task is about: scenario, domain, language,
deployment form, stack. Write `difficulty_carrier` as the interaction that
makes the task hard, not the repair. Write `fingerprint` as the surface axes
later phases compare against: entrypoint file names, distinctive nouns,
language, domain, deployment.

Do not record the defect file, the repair steps, or the wording of
`instruction.md`.

### Step 03: apply the gate

Set each `hard_checks` value from evidence. `package_present` means the layout
above exists. `nop_failed` means nop reward was `0`. `oracle_passed` means
oracle reward was `1`. `license_known` requires a license file or equivalent
notice in the seed. `target_alignment` requires an intersection with the
requested language, domain, subdomain, and tag values.

The seed's own container count and GPU allocation are facts about that task,
not a ceiling on the tasks generated from it, so record them and do not reject
on them. Reject before scoring when `target.deployment` pairs
`container=multiple` with `gpu=required`: the Daytona backend cannot run that
pair, whatever the seed looks like. `steps` and `verifier` are synthesis
choices and are not checked here.

`environment_contract.resources` must declare `cpus`, `memory_mb`, and
`storage_mb` as numbers within the Harbor caps: `cpus <= 4`,
`memory_mb <= 8192`, `storage_mb <= 10240`. A seed whose `task.toml` asks for
more than that cannot be the envelope later phases respect, so record the cap,
not the over-cap request. `gpus` stays `0` unless the seed allocates one.

If any hard check fails, set `decision` to `reject`, list the blocker, and do
not use a passing score to override it. Otherwise score completeness,
buildability, and task potential in `[0, 1]`. Read `generation.min_repo_score`
and set `decision` to `accept` only when every hard check is true and all
three scores meet that threshold.

### Step 04: self-check, then remove the seed

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 01_seed_gate
python /opt/terminaltraj/scripts/phase_contract.py check-seed-gate \
  /synthesis/input/target_spec.json \
  /synthesis/state/01_seed_gate.json
```

Fix every reported issue. Then move the seed off the shared volume:

```bash
mkdir -p /tmp/semina-consumed
mv /synthesis/input/seed /tmp/semina-consumed/seed
test ! -e /synthesis/input/seed
```

## GATE

The phase passes only when both trials matched, the handoff exists with no
seed file contents, both contract commands succeed, and `/synthesis/input/seed`
is gone.
