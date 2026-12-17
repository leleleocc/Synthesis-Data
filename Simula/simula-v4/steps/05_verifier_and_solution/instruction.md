# Phase 05: verifier and task

## ROLE

Create a Harbor `task.toml`, a Harbor reference solution, and calibrated
verifiers for every phase 04 candidate. Own `/synthesis/state/05_verifier.json`.

## BOUNDARIES

- Do not change upstream handoffs, root or step instructions, or the sealed
  environment. Candidate environment edits are limited to baking inline
  verifier dependencies as defined in `tests.md`. If the instruction already
  rules out the shallow path, send the candidate back to phase 04. Do not
  rewrite the instruction here.
- Do not install packages from verifier entries.
- Do not retain calibration repairs, solved outputs, or runtime state in
  the candidate's initial environment. The only persistent solution is the
  Harbor `solution/solve.sh` defined below; it is not copied into the agent image.
- Do not let a subagent write outside its assigned tree. The solution writer
  writes only `candidates/<id>/solution/`. The verifier writer writes only that
  candidate's `task.toml`, verifier trees, and permitted environment edits.
- Do not show the solution writer `instruction.md` or any verifier file. Do not
  show the verifier writer `solution/` or `solve.sh`. Neither writer may read
  the other's output. Cross-validation returns only the observed failure, never
  the other side's files.

## INPUTS

- `/synthesis/state/02_environment.json`
- `/synthesis/state/03_simula_plan.json`
- `/synthesis/state/04_task_design.json`
- `/synthesis/output/candidates/<id>/`

Join each candidate to its sealed slot by id. The slot, parent `plan.global`
row, `plan.difficulty`, environment contract, and phase 04 instructions define
the task. For hard/ultra, also consume:

- `slot.accept` - joint invariant and the reject[] ids
  (`wrong_cause` / `fabricate` / `partial_fix` / `narrow_scope` / `symptom_site`) to kill
- `slot.failure` and `candidate.failure_realization` - shallow green path must
  not be the pass condition; later_probe is what the joint check probes

For `deployment.steps=multiple`, the design record's `steps` list gives the
order of the existing `steps/<name>/instruction.md` files.

Read these references under `/opt/terminaltraj/skills/simula-synthesis/`:

- `references/task-toml.md`
- `references/tests.md`

## HANDOFF

For each candidate, produce `task.toml`, an executable
`candidates/<id>/solution/solve.sh`, and the selected verifier trees:
root `tests/`, step-local `steps/<name>/tests/`, or shared root tests used by
native steps. Each selected tree has an executable `test.sh` and its required
fixtures and helpers. `solution/` holds only `solve.sh`. Harbor's Oracle agent
uploads that directory to `/solution/` and executes `solve.sh` directly; the
agent image must not COPY it.

The handoff contains a `verifiers` list with one record per candidate:
`candidate_id`, `checked_requirements`, optional `negative_cases`, and a
deterministic status. `checked_requirements` maps every instruction success
condition, including relevant negative-space requirements, to an assertion.
Hard/ultra records must include a `joint` mapping and list-form
`negative_cases` joined to `accept.reject`:

```json
"negative_cases": [
  {"id": "wc-replicaof-only", "class": "wrong_cause", "must_fail": true, "executed": true},
  {"id": "fab-marker-report", "class": "fabricate", "must_fail": true, "executed": true},
  {"id": "pf-advertised-only", "class": "partial_fix", "must_fail": true, "executed": true}
]
```

Join `id` values to the sealed `accept.reject` case ids; `class` must match.
Every entry must have `must_fail: true` and `executed: true` after a real
disposable run, and the handoff records the command and the reward that run
returned. A case whose only evidence is the flag itself was not executed.
Object-by-class form was removed. The main agent owns this index;
`oracle_tools` remains in the design index.

## WORK

### Step 01: prepare and delegate

Run `python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 05_verifier`.
Process each candidate, delegating within available capacity. Spawn two
subagents per candidate and keep them mutually blind.

Give the solution writer the sealed slot (`accept`, `failure`, `coupling`,
`amplifiers`), `candidate.failure_realization`, the candidate environment tree,
and environment-contract fields. Do not give it `instruction.md`, `tests/`,
`steps/*/tests/`, or `task.toml`. It writes only `solution/solve.sh`.

Give the verifier writer the slot (including `accept` and `failure`), parent
global row, `plan.difficulty`, design record (including `failure_realization`),
environment-contract fields, candidate paths, and the two references above.
Do not give it `solution/` or describe what `solve.sh` does.

Paste the shared environment facts into both assignments verbatim. Do not
summarize them: a writer told a path or a toolchain it cannot check writes a
script that fails on the first run. Both writers get the same facts, so
neither learns what the other will write.

- The candidate `environment/Dockerfile`, full text. It is the only record of
  what the image contains.
- The source tree as `find` prints it under `candidates/<id>/environment/`,
  and the image path each entry lands at. Read the `COPY` and `WORKDIR` lines
  and state both. A writer repairs files on the host path; the script it writes
  must reference the image path, since Harbor runs `solve.sh` from `/solution/`
  inside the built image.
- The commands the image actually installs, taken from the Dockerfile. A script
  may call only these. The phase container's own `python3` is not in the image.
- Toolchain versions the build pins: compiler, lockfile version, base image
  tag. A lockfile the pinned compiler cannot parse is a fact to hand over, not
  one for the writer to discover.

### Step 02: disclosure, then implement

Before either writer starts, read the instruction against the slot. The
shallow path in `failure` / `failure_realization` must still look like a
plausible repair after the instruction is read. Send the candidate back to
phase 04 when the instruction already says that path is wrong: it names the
cause, the component to change, or the record the shallow fix would drop.
An acceptance criterion that states the healthy end state is not a leak.
Phase 04's `one_edit_would_fail` flag is not this check.

### Step 03: implement and calibrate

Create the manifest using `task-toml.md`, preserving every `deployment` value.
Match native `[[steps]]` to phase 04's ordered step instructions and match each
instruction suffix to its effective timeout. Add a `[solution]` table. Harbor
parses it as `SolutionConfig` with only `env` (`dict[str, str]`, default `{}`);
the Oracle always injects `DEBIAN_FRONTEND=noninteractive` on top of that.

The solution writer produces the Harbor reference solution from the slot, not
from the tests and not from the instruction:

1. `solution/solve.sh` is executable, starts with `#!/bin/bash` and
   `set -euo pipefail`, and repairs the planted defect in the candidate
   environment. Harbor runs this file directly.
2. It must know the trap. `accept` is the joint invariant it has to reach.
   `failure` and `failure_realization` name the shallow green path it must not
   stop at. A script that only performs that shallow fix is not a solution.
3. It performs the real repair in the environment the agent sees. Do not echo a
   precomputed answer, write the reward file, or read `/tests/`.
4. It must not mention `tests/`, `test.sh`, or `reward.txt`.

Design the verifier as an accept-gate using `tests.md`, without reading
`solution/solve.sh`:

1. Start from `accept.joint` (both coupled constraints).
2. Derive the slot mode's own reject class and fabricate errors from the sealed
   `accept.reject` ids and from `failure` / `failure_realization` (the shallow
   green path is a wrong-cause or partial-fix case, not a pass).
3. Write assertions that reject those errors. Existence, exit-0, and parse-only
   oracles are invalid under hard/ultra band policy.
4. Map every assertion in `checked_requirements`, including `joint`.

Bake verifier dependencies into the appropriate image and keep fixtures,
goldens, and helpers in the selected tests tree.

Cross-validate only after both writers finish, in disposable runtimes, and
reset between cases. The positive case is the unmodified `solution/solve.sh`:
it must pass the actual verifier. Relevant wrong solutions, including every
sealed shallow fix, must fail. For hard/ultra, every sealed reject id must
appear under `negative_cases` with a real executed run that failed, including
the shallow fix from `failure` / `failure_realization`. Follow `tests.md` for
reset, native-step sequencing, determinism, and recalibration after edits.

If `solve.sh` fails, or a sealed shallow fix passes, tell the writer that owns
the defect only the observed failure (which check failed, or which reject id
passed). Do not attach the other writer's files, and do not rewrite one side
to match the other. A solution edited against the tests, or tests edited
against the solution, is invalid; both must still derive from the slot.
Return completed paths, requirement mappings, negative-case results, and
executed calibration evidence.

### Step 03: collect and validate

Wait for every delegated task to finish; resume or complete unfinished work.
Inspect the files and calibration results before completing the verifier
index. Check shell syntax with `bash -n` on every `test.sh` and `solve.sh`,
confirm `solution/solve.sh` is executable and is the only file under
`solution/`, and confirm `task.toml` has a `[solution]` table whose only key
is `env`. Check manifest alignment, joint coverage, negative-case completeness
against sealed reject ids, and verifier form diversity across the batch.
Repair missing or inconsistent artifacts without letting either writer see the
other's files.

## GATE

Finish only when every candidate has a valid manifest, an executable
`solution/solve.sh` that passes the verifier, deterministic executable
verifiers, successful negative calibration (fabricate plus the slot mode's own
reject class), and a complete record. Both commands must succeed:

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 05_verifier
python /opt/terminaltraj/scripts/phase_contract.py check-verifiers \
  /synthesis/state/04_task_design.json \
  /synthesis/state/05_verifier.json \
  /synthesis/output/candidates
```

Resolve all reported errors before returning the handoff.
