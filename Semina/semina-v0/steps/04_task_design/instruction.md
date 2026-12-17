# Phase 04: task design

## ROLE

Create one candidate per sealed plan slot: self-contained task instructions,
a customized environment, and an entry in `/synthesis/state/04_task_design.json`.

## BOUNDARIES

- Do not modify upstream handoffs. There is no shared base environment.
- Do not open `/synthesis/input/seed/` or copy any seed file. If that directory
  still exists, stop.
- Do not create task manifests or verifier tests in this phase.
- Build the candidate image once, before planting. A build that fails is not
  done, and no fault is planted on an image that does not build. Do not run the
  image again after that one build, and do not iterate it.
- Do not let subagents write outside their assigned candidate's root or step
  `instruction.md` files and `environment/`.

## INPUTS

- `/synthesis/state/03_semina_plan.json`
- `/synthesis/state/01_seed_gate.json` (`environment_contract` and `fingerprint` only)

The slot, its parent `plan.global` row, and `plan.difficulty` define the task.
Read every slot field and apply it; do not treat the slot as a summary to
sample from. Phase 03 already folded the scenario, the hardness, the domain,
the language, and the deployment into the slot. Do not reopen the meta-task
to override a slot field. The parent row's `base` is the foundation this phase
builds: `stack`, `start_state`, `outcome`, and `envelope`. Read it; do not
infer a stack or a start state from the `scenario` sentence. `envelope` is the
resource and network limit the image must fit, and it overrides the wider
`environment_contract` where the two differ. Write a new environment for the
slot. Do not clone a repository and do not start from a seed Dockerfile.

Read these resources under `/opt/terminaltraj/` before delegating:

- `skills/simula-synthesis/references/instruction.md`
- `skills/simula-synthesis/references/environment.md`, candidate-copy section
- `docs/difficulty.md`, the shared difficulty definition
- `docs/failure-mode.md`, the failure modes a candidate may and may not cause

### Sealed difficulty fields (Schema v2.1 slim)

Every slot carries `coupling` (`a`, `b`, `interaction`, `residue`) and an
`amplifiers` list of `{axis, plant, still_broken}`. Hard/ultra carry 1-2
amplifiers (ultra: 2, including a feedback-class axis). There is no 3-4 axis
quota. Realize exactly the axes in the list; do not add one it omits.

Hard/ultra slots also seal:

- `failure` - mode, first_see, belief, shallow green path, later_probe,
  amplifier, optional belief_lock
- `accept` - joint invariant and reject[] kills
  (`wrong_cause` / `fabricate` / `partial_fix`) phase 05 must execute

Each coupling / failure / amplifier text is a design input for this phase, not
phrasing for the instruction. The instruction shows phenomena and must not
reveal which repair fails, which shortcut is tempting, which explanation is
wrong, which observation distinguishes them, the failure mode, or the belief.

`plan.deployment` is the request copied from the target spec, and each slot's
`deployment` is the value this candidate must realize. The five keys bind the
candidate:

- `container`: `single` writes a Dockerfile; `multiple` writes compose with
  primary service `main`. Use the slot's `deployment.container`. Do not add
  compose to a single-container task or drop it from a compose task.
- `verifier`: `inline` puts the verifier in the candidate environment;
  `separate` puts it in its own image. Phase 05 writes the verifier. Record the
  choice so that phase can follow it; do not build either image here.
- `steps`: `single` writes the root `instruction.md`; `multiple` writes at
  least two `steps/<name>/instruction.md` files that share one environment and
  preserve runtime state in execution order, and records that order.
- `gpu`: `none` leaves GPUs at 0; `optional` may use 0 or 1; `required` sets
  `resources.gpus = 1`. Do not add a GPU `base.envelope` does not allow.
- `mcp`: `none` adds no MCP server; `optional` and `required` need a server
  whose stdio `command` exists in the candidate environment. Agent network is
  `public`, so an HTTP MCP url is reachable.

`plan.difficulty` is the work band from `docs/difficulty.md`. Read that document
and use it as the primary standard for the candidate. The band decides what the
agent must reason through, what the environment must make load-bearing, and how
much the instruction may reveal. A candidate that is solvable without the
reasoning its band requires is not done, even if every slot field is present.
Do not relabel the band. Difficulty is the reasoning required before the method
is known; enlarging the environment, adding edits, or shortening the instruction
does not raise it. **Opacity is not difficulty.**

For Harbor layout examples, consult
https://github.com/harbor-framework/harbor/tree/main/examples/tasks.

## HANDOFF

For each slot id, produce the layout selected by `deployment.steps`:

```text
/synthesis/output/candidates/<id>/environment/
/synthesis/output/candidates/<id>/instruction.md               # single
/synthesis/output/candidates/<id>/steps/<name>/instruction.md  # multiple
```

For `steps=multiple`, also record an ordered `steps` list of at least two
unique step names in the design record; a root instruction is not required.

For `steps=multiple`, also produce the ordered native step instructions
under `/synthesis/output/candidates/<id>/steps/<name>/instruction.md`. These
files belong to phase 04; phase 05 consumes them and adds only the matching
manifest and verifier entries. Visit
https://docs.harborframework.com/core-concepts/tasks/multi-step#adding-step-specific-environment-files
for more multi-step information.

The design index contains a `candidates` list. Each record has `id` and
`oracle_tools`; a multiple-step record also has its ordered `steps` names.
Hard/ultra records also carry `failure_realization`:

```json
{
  "id": "c1",
  "oracle_tools": ["redis-cli", "redis-server"],
  "failure_realization": {
    "mode": "false-premise",
    "env_changes": [
      "environment/redis.conf: alter AOF/fsync under crash path",
      "environment/entrypoint.sh: seed partial backlog on replica"
    ],
    "first_see_from": "runtime state after entrypoint boot; not instruction text",
    "shallow_path": "replicaof retarget + restart yields healthy-looking INFO",
    "later_probe": "post-restart durable read probe; unavailable before shallow path",
    "scope_missing": "only when mode is narrow-scope: the unopened in-repo locus",
    "anchor": "only when mode is symptom-anchor: the emitted site that is not the cause",
    "checklist": {
      "residue_triggered": true,
      "shallow_verified": true,
      "probe_not_first_command": true,
      "one_edit_would_fail": true,
      "joint_kills_wrong_cause": true
    }
  }
}
```

`env_changes` must name paths, services, or entrypoints (path-level realization,
not vague intent). `mode` must equal the sealed `slot.failure.mode`. When
`checklist` is present, every flag must be true. Easy/medium omit
`failure_realization`. Do not copy `failure`, `accept`, `coupling`, or
`amplifiers` into the design index beyond `failure_realization`.

Task attributes are resolved from the plan by id. The main agent owns this
index.

## WORK

### Step 01: prepare and delegate

Run `python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 04_task_design`.
Create each candidate directory and register its id in the design index as the
directory is created. Write `environment/` from the slot. Do not
copy a shared base and do not copy the seed.

Assign one subagent per slot, scheduling within available capacity. Apply
progressive disclosure only to the spec: the subagent must not reread
`/synthesis/input/target_spec.json`, because the slot already carries it.
Carry full context otherwise. Paste the following verbatim into every
assignment, so the subagent does not re-read or truncate them:

- the slot's complete field set, every key and value (including `failure` and
  `accept` when present)
- the full parent global row
- `plan.difficulty`
- the complete text of `docs/difficulty.md`
- the complete text of `docs/failure-mode.md`
- the complete text of `references/instruction.md`
- the parent row's `base` object, which the subagent builds before it plants
- the environment-contract excerpts the slot uses: paths, entrypoints,
  topology, and resource limits
- `fingerprint` from phase 01, so the written files can be checked against it
- the assigned candidate output paths

Do not include other slots. A summary or a path in place of one of these
documents is not full context.

### Step 02: design the candidate

Each subagent completes its assigned instruction and environment. Write the
environment in two passes, and do not start the second until the first has
built.

**Build the base first.** Write `environment/` from the parent row's `base`,
not from the slot. `base.stack` is the runtime to install, `base.start_state`
is the state the entrypoint must already hold, and `base.envelope` is the
resource and network limit. The image must build and the entrypoint must reach
that start state before anything else happens. Build it once:

```bash
docker build -t semina-base-<id> candidates/<id>/environment
```

A build that fails is fixed in the Dockerfile and rebuilt. Do not plant a fault
to make a build pass, and do not shorten the Dockerfile to make it pass. When
the slot asks for a mechanism or a `container` value the meta-task cannot host,
phase 03 already rewrote `base` to say so: build that `base`, not the original
meta-task. This is the only build this phase runs. Do not run the image, and do
not rebuild it after the faults go in.

**Then plant.** Design the faults in this **failure-first** order (instruction
last), on top of the base that already builds:

1. Realize coupling and `residue` in the candidate environment. A slot with
   no `failure` has no shallow path: the hardness is the coupling itself.
2. Realize the failure timeline for hard/ultra: first_see -> belief ->
   shallow green path -> later_probe. `failure.shallow` is the path that
   looks done and `failure.later_probe` is why it stays broken. Plant
   path-level `env_changes`. A slot with no `failure` has no shallow path,
   so do not invent one to fill the timeline.
3. Realize each amplifier only if it changes the correct repair.
4. Write the instruction last: the phenomenon, then the acceptance criterion.
   The phenomenon is what is broken. The acceptance criterion is the healthy
   end state, not the cause and not which shallow fix fails.
5. Fill `failure_realization` (and `checklist`) for hard/ultra.
   `one_edit_would_fail` records that the planted failure needs more than the
   shallow path. It is not evidence that the instruction withholds the repair.
   Set a checklist key only after the check it names was done: the shallow
   path was run and passed, the later probe was run and failed, and the
   instruction was read back against the shallow path. A key set because the
   slot says it should be true was not checked.
6. Self-check band reject tests in `docs/difficulty.md`. If one keyword + one
   edit would pass, deepen the failure in the environment. Do not shorten the
   instruction, and do not name the repair, and call it hard.

`docs/difficulty.md` is the standard for the band; do not substitute the slot
prose for it. Use `docs/failure-mode.md` to decide which failure the candidate
may cause. A hard or ultra candidate induces the sealed `failure.mode`
(false premise, false shortcut, capability limitation, narrow scope, or symptom
anchor). A `narrow-scope` candidate realizes both the visible locus and
`scope_missing`; a `symptom-anchor` candidate emits `anchor` from the
environment and never names that file in the instruction. It must not depend
on an environment blocker, a knowledge gap, an untested requirement, or a first
step the agent cannot verify.

- Use `mechanism` and `angle` to establish the current situation as
  observable phenomena. Use parent `oracle_types` to define the end state.
  Name an output path only when the agent must create that artifact. Do not
  copy environment paths, commands, or fixture layout into the instruction.
- Realize `coupling` and each `amplifiers[]` item in the environment. The
  instruction states the phenomenon and the acceptance criterion, not the
  causal link and not which shallow fix fails. Apply `plan.difficulty` using
  the shared definition and its disclosure rules. Keep a symptom the agent
  cannot observe without already solving the task. Do not add the command,
  path, or reproduction steps that produce it; those stay in the environment.
  Do not quote or paraphrase coupling/failure text. Do not name a defect file,
  a planted fault, a prescribed repair, the failure mode, the belief, or the
  distinguishing probe.
- Use `entrypoint` and `input` for task paths and keep domain, language, and
  terminology consistent with the parent global row. For `steps=multiple`,
  write a sequence of observable stages in the step instruction files and
  return their execution order.
- Write the environment, scripts, and assets for this slot's starting
  state. Follow the environment rules for topology, runtime dependencies, and
  MCP wiring. Do not vendor the seed's source tree.
- Compare the written files to `fingerprint`. A candidate whose entrypoint
  files, distinctive nouns, language, domain, and deployment all match the
  seed fingerprint is the seed rewritten. Send it back.

Apply the instruction reference's quality and format rules. Return the
completed paths and the available tools needed to verify the acceptance criteria.

### Step 03: collect and validate

Wait for every candidate subagent to finish and collect its result. Resume or
complete unfinished work before proceeding. Inspect the actual files against
the assigned slot, the environment contract, and the referenced quality rules;
record each candidate's `oracle_tools`, native step order, and (hard/ultra)
`failure_realization` in the design index.

Gate order for each candidate:

0. **Base builds.** The image built once before any fault was planted, and the
   Dockerfile still carries the base it built from. A candidate whose image was
   never built, or whose build passed only after a fault was planted, goes back.
1. **Failure realization** (hard/ultra): structure present; mode matches sealed
   failure; path-level `env_changes`; checklist flags true when present.
2. **Residue** triggerable in the environment.
3. **Joint invariant** non-trivial (not existence / exit-0 / parse-only).
4. **Difficulty band reject tests** from `docs/difficulty.md`.
5. **Forbidden failure modes** from `docs/failure-mode.md`.
6. **Amplifier coverage**: every sealed amplifier realized with a real repair
   effect (`plant` / `still_broken` hold in the env).
7. **Disclosure / concision**: phenomena only; no failure/coupling leak; no
   path, command, flag, socket, or helper the agent can find by inspecting the
   environment; no reproduction recipe. An output path is allowed only for an
   artifact the agent must create. Delete sentences that do not change the
   broken outcome or end state. Concision is required; do not enforce it with
   a word cap. Opacity is not difficulty.
8. **Deployment / `bash -n`**.

Send the candidate back when any gate fails. Do not relabel the band.

Check shell scripts with `bash -n`. Review instruction diversity across the
batch: openings, acceptance criteria, and environment changes must reflect the
distinct slots (including distinct failure modes when the plan varied them).
Repair any missing, inconsistent, or invalid candidate files.

## GATE

Finish only after all subagent work is complete, every slot has a valid candidate,
the design index is complete, and both commands below succeed:

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 04_task_design
python /opt/terminaltraj/scripts/phase_contract.py check-design \
  /synthesis/state/04_task_design.json \
  /synthesis/output/candidates
```

Resolve all reported errors before returning the handoff.
