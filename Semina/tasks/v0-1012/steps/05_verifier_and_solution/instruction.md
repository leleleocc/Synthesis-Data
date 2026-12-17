# Phase 05: verifier and solution

## ROLE

Write `task.toml`, `solution/solve.sh`, and the verifier for every phase 04
candidate. Own `/synthesis/state/05_verifier.json`.

## BOUNDARIES

- Do not change upstream handoffs, instructions, or the sealed environment.
  The only environment edit is baking inline verifier dependencies, as
  `references/tests.md` defines.
- Do not install packages from `tests/test.sh`.
- Do not leave calibration repairs, solved outputs, or runtime state in the
  candidate. `solution/solve.sh` is the only persistent solution. Do not COPY
  it into the agent image.
- A writer writes only its assigned tree. Neither writer reads the other's
  output. Cross-validation returns the observed failure only.

## INPUTS

- `/synthesis/state/02_meta_brainstorm.json`
- `/synthesis/state/03_semina_plan.json`
- `/synthesis/state/04_task_design.json`
- `/synthesis/output/candidates/<id>/`

Join each candidate to its sealed slot by id. The slot, parent `plan.global`
row, `plan.difficulty`, and the phase 04 instruction define the task. For
`deployment.steps=multiple`, the design record's `steps` list is the order of
the existing `steps/<name>/instruction.md` files.

Read under `/opt/terminaltraj/skills/simula-synthesis/`:

- `references/task-toml.md` — manifest. Verifier writer only.
- `references/tests.md` — verifier tree, including separate mode. Verifier writer only.

Do not open `skills/harbor-task-creator/SKILL.md`. Its field reference is
`skills/harbor-task-creator/references/task-toml-reference.md`, named from
`task-toml.md`.

## WRITERS

Spawn two subagents per candidate. Same inputs, disjoint outputs.

Both see the sealed slot (`accept`, `failure`, `coupling`, `amplifiers`),
`candidate.failure_realization`, `instruction.md`, the candidate environment,
and environment-contract fields.

Solution writer also sees nothing else. It does not see `tests/`,
`steps/*/tests/`, `task.toml`, or either reference above. It writes only
`candidates/<id>/solution/solve.sh`.

Verifier writer also sees the parent global row, `plan.difficulty`, and the
two references. It does not see `solution/` and is not told what `solve.sh`
does. It writes `task.toml`, the selected verifier tree, and the inline
dependency bake.

## HANDOFF

Per candidate: `task.toml` from `task-toml.md`; executable `solution/solve.sh`
as the only file under `solution/`; selected verifier tree (`tests/`,
`steps/<name>/tests/`, or shared root tests) with executable `test.sh`.

`verifiers[]` has one record per candidate: `candidate_id`,
`checked_requirements`, `negative_cases`, deterministic status.
`checked_requirements` maps every instruction success condition, including
negative space, to an assertion. Hard/ultra includes `joint` and a list joined
to `accept.reject`:

```json
"negative_cases": [
  {"id": "wc-replicaof-only", "class": "wrong_cause", "must_fail": true, "executed": true}
]
```

`id` and `class` match the sealed reject entry. `executed: true` only after a
real disposable run. The main agent owns this index. `oracle_tools` stays in
the design index.

## WORK

### Step 01: delegate

```bash
python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 05_verifier
```

Paste the shared environment facts into both assignments verbatim. Do not
summarize them: a writer that is told a path or a toolchain it cannot check
will write a script that fails on the first run. Both writers get the same
facts, so neither learns what the other will write.

- The candidate `environment/Dockerfile`, full text. It is the only record of
  what the image contains.
- The source tree as `find` prints it under
  `candidates/<id>/environment/`, and the image path each entry lands at. Read
  the `COPY` and `WORKDIR` lines and state both. A writer repairs files on the
  host path and the script it writes must reference the image path, since
  Harbor runs `solve.sh` from `/solution/` inside the built image.
- The commands the image actually installs (`apt-get install`, `cargo`, `go`,
  base image packages), taken from the Dockerfile. A script may call only these.
  The phase container's own `python3` is not in the image.
- Toolchain versions the build pins: compiler, lockfile version, base image
  tag. A lockfile the pinned compiler cannot parse is a fact to hand over, not
  one for the writer to discover.

### Step 02: write

Solution writer, from the slot and the instruction, not from the tests:

1. Executable `#!/bin/bash` and `set -euo pipefail`. Harbor runs this file
   from `/solution/`.
2. Reach `accept`. Do not stop at the shallow path in `failure` /
   `failure_realization`.
3. Repair the environment the agent sees. Do not echo a precomputed answer,
   write the reward file, or read `/tests/`.
4. Do not mention `tests/`, `test.sh`, or `reward.txt`.

Verifier writer, from `tests.md`, without reading `solve.sh`:

1. `accept.joint` is the pass condition.
2. Each `accept.reject` id, and the shallow path, is a case that must fail.
3. Existence, exit-0, and parse-only oracles are invalid for hard/ultra.
4. Map every assertion in `checked_requirements`, including `joint`.
5. `verifier=separate`: follow the separate-verifier section of `tests.md`.
   Do not assume Harbor uploads `tests/`.

### Step 03: calibrate

After both writers finish, run disposable copies and reset between cases.
Unmodified `solve.sh` must pass. Wrong solutions must fail: every sealed
reject id, including the shallow path. On a mismatch, return only the observed failure to the writer
that owns it. Do not attach the other writer's files. A solution edited to
match the tests, or tests edited to match the solution, is invalid.

### Step 04: collect

`bash -n` every `test.sh` and `solve.sh`. `solution/solve.sh` is executable
and alone under `solution/`. `[solution]` has only `env`. Manifest matches the
slot. `negative_cases` covers every sealed reject id.

## GATE

Every candidate has a valid manifest, a `solve.sh` that passes, and a
deterministic verifier whose negative cases failed. Both commands succeed:

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 05_verifier
python /opt/terminaltraj/scripts/phase_contract.py check-verifiers \
  /synthesis/state/04_task_design.json \
  /synthesis/state/05_verifier.json \
  /synthesis/output/candidates
```
