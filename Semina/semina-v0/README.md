# Semina synthesis v0

This Harbor trial turns one already-qualified Harbor seed task and one
generation spec into one or more new executable Harbor tasks. It uses seven
small phases. Each phase consumes its declared inputs and sealed upstream
handoffs and writes the artifact it owns. No seed file is reused.

Schema v2.1 slim (see root `docs/simula-difficulty-schema-v2.md`) thickens the
difficulty contract without changing the 01-07 phase split: hard/ultra slots
plan **coupling + 1-2 amplifiers**, a primary **failure** (false-belief timeline),
and **accept**; phase 04 records **failure_realization**; phase 05
executes **negative_cases** for fabricate plus the slot mode's own reject class
(`wrong_cause`, `partial_fix`, `narrow_scope`, or `symptom_site`). Opacity
is not difficulty. Phase 07 difficulty criteria stay advisory.

`/synthesis/input/target_spec.json` is the immutable input for phases 01-03.
Phase 03 converts it into `03_semina_plan.json`. After that conversion every
slot is the fullest Harbor-task preview JSON, including all five
`deployment` and, for hard/ultra, sealed `failure` +
`accept`. Later phases join that plan by slot id and must not
reread the full target spec. Subagents in phases 04 and 05 receive only the
current slot, its parent global row, plan difficulty, and the reference
sections required for that candidate.

## Input

Harbor uploads the first step workdir as `/synthesis/input/`. The spec names
the seed directory next to it:

```json
{"seed": {"path": "seed"}}
```

That uploads as `/synthesis/input/seed/`. Phase 01 is the only reader. It
validates the Harbor package, runs nop (reward `0`) then oracle (reward `1`),
writes a condensation, and moves the seed to `/tmp/semina-consumed/seed`.
The condensation records a content hash, a surface, a fingerprint, and an
environment envelope. It does not record the defect, the repair, the files
`solve.sh` touched, or the instruction wording. The target spec also carries
languages, domains, subdomains, tags, difficulty, oracle types, optional
mechanisms, optional deployment dimensions, and `generation.max_candidates`.

## Pipeline

```text
01_seed_gate           validate the seed, run nop/oracle, condense, move the seed off the volume
02_meta_brainstorm     invent max_candidates x 3 surfaces, keep max_candidates that leave the seed
03_semina_plan         bind each meta-task to a Schema v2.1 slim slot; do not change the scenario
04_task_design         write a new instruction and environment; reject a seed fingerprint match
05_verifier_and_solution per-candidate task.toml, solution/solve.sh, joint oracle, calibrated negative_cases
06_package             assemble every valid candidate; reject a byte-identical seed copy; nop; oracle
07_review              Static Checks + Implementation Rubric; reject a substantive seed duplicate
```

Phase 02 reads only the condensation. It invents
`generation.max_candidates` times three surfaces before it applies the filter,
then keeps exactly `max_candidates`. Each kept meta-task differs from the seed
on at least three of scenario, domain, language, deployment, and stack, and
differs from the other kept tasks. A framework rename of the same scenario is
rejected. Phase 02 writes no traps and no shared base environment.

Phase 03 reads the meta-task, not the seed. It adds the Schema v2.1 slim slot
(mechanism, coupling, failure, accept, amplifiers) onto the fixed scenario and
must not change that scenario. It writes every slot with `deployment` for
container mode (`single|multiple`), step mode (`single|multiple`), verifier mode
(`separate|inline`), GPU (`none|optional|required`), and MCP
(`none|optional|required`). `container` matches the meta-task deployment.
If the target lists values, the batch covers them. If a dimension is
unconstrained, the slot freezes the default (`single`, `inline`, `single`,
`none`, `none`) unless that meta-task is compose (`container=multiple`).
Slot `mechanism` is the closed diversity axis. Every slot is compound:
structured `coupling` + `amplifiers` (hard 1-2, ultra 2 with a feedback-class
axis). Hard/ultra also seal `failure` and `accept`. Optional target fields
`difficulty_policy`, `induced_modes`, and `complexity_axes` narrow defaults.

Phase 04 and phase 05 use progressive disclosure. Quality and Harbor file
format live in `simula-synthesis/references/`: design is failure-first
(environment realizes coupling + failure timeline, instruction last); the
instruction describes phenomena only; the verifier consumes
`accept` and executes negative cases for wrong-cause /
fabricate / partial-fix, then proves the joint invariant. Env and `task.toml`
are customized to the slot. Hard and ultra instructions state observable
symptoms and outcomes without diagnosing a defect site; the agent discovers
the locus and satisfies both coupled constraints (ultra: they share state).
Across a batch, instructions must not be one template with swapped paths.

Phase 05 owns `task.toml`. A single-step task sets agent timeout 7200,
verifier 600, and build 600. A multiple-step task sets build 600 and, on
every step, agent 1800 and verifier 300. Harbor
uses shared `tests/test.sh` or native `steps/<name>/tests/test.sh` entries;
those scripts must not install packages.
Canonical pins are `pytest==9.1.1` and `pytest-json-ctrf==0.5.2`, baked
into the candidate `environment/Dockerfile` when inline or
`tests/Dockerfile` when separate. Across a batch of two or more
candidates, verifier form must not be monolithic.

Phase 05 also writes a Harbor reference solution, `solution/solve.sh`. Both
writers see the sealed slot (`accept`, `failure`, `coupling`, `amplifiers`),
`instruction.md`, the candidate environment, and `failure_realization`. The
solution writer does not see `tests/` or `task.toml`. The verifier writer does
not see `solution/` or a description of what `solve.sh` does. Mutual blindness
is only about each other's outputs. The positive calibration case is
`solve.sh`; hard/ultra must also execute every sealed accept.reject id under
`negative_cases` with `must_fail` and `executed` true, and map `joint` in
`checked_requirements`. A mismatch returns only the observed failure to the
writer that owns it. Reset between cases and keep solved state out of the
initial candidate environment. `solve.sh` ships in the package and is not
copied into the agent image.

Phase 06 assembles candidates, then runs `Task.is_valid_dir()` and
`TaskConfig.model_validate_toml()`. After that it runs
`harbor run -a nop` and then `harbor run -a oracle` on every package
(`-p <task-dir> --jobs-dir "$SIMULA_JOBS_DIR"`; actual `[environment].gpus > 0`:
add `-e daytona`). Nop reward 0 means the environment built and a no-op agent
did not complete the task. Oracle reward 1 means `solution/solve.sh` passed the
packaged verifier. A nop reward other than 0 is repaired in the assembled
environment. An oracle reward other than 1 is repaired in the packaged
`solution/solve.sh`, using the sealed slot and `failure_realization` as the
reference, or in the assembled environment. Both trials are then re-run until
nop returns 0 and oracle returns 1. Phase 06 does not edit the instruction or
`tests/` to make oracle pass. The final gate permits environment repairs and a
repaired `solve.sh`, while preserving instruction, tests, steps, and task
config apart from `[task].name` identity. GPU plus compose is rejected before packaging.

Phase 07 re-runs those Harbor library checks, then spawns two independent
read-only reviewers per candidate, in parallel when capacity allows. The
Static Review Agent applies `environment/docs/static-checks.md`. The
Implementation Review Agent applies `environment/docs/task-implementation.toml`
with taxonomy and shared difficulty guidance. Both inspect the current package
without earlier design reasoning. The main phase agent waits for both reports,
owns all repairs, and requests affected re-reviews after edits.
Per-item results stay in `07_review.json` under `review_reports`.
The review contract requires both reports to cover all named checks and
derives their pass flags from non-advisory failures.

`difficult` and `essential_difficulty` are advisory in phase 07: they do not
block publication or trigger added complexity or difficulty relabeling.
Verification, alignment, security, and other applicable blocking criteria
still have to pass. Do not fetch TASK_REVIEW_AUTOMATION.md. Skip Agent
Trials, Cheat, Fortify, AI-detection, and Docker Build. Oracle is required:
after any packaged edit, re-run nop and oracle. Nop reward is 0; oracle reward
is 1. GPU
packages inherit `DAYTONA_API_KEY` from the factory environment (`chmod 600` on `.env`;
never COPY into the image or a package). A failing static check or blocking
rubric criterion is repaired in the packaged task with the smallest change that
makes it pass (environment, tests, or `solution/solve.sh`; instruction.md only
for heading, path, or suffix failures). After every repair, re-run nop and
oracle and repeat until nop returns 0 and oracle returns 1. Do not bounce that
repair to phase 05. Only the latest `publish` result enters
`07_review.release_candidate_ids`. Do not write `release_manifest.json`.

When uncertain about compose, GPU, MCP, or `[[steps]]` layout, consult
https://github.com/harbor-framework/harbor/tree/main/examples/tasks.

## Artifacts

State handoffs are under `/synthesis/state/`:

```text
01_seed_gate.json
02_meta_brainstorm.json
03_semina_plan.json
04_task_design.json
05_verifier.json
07_review.json
```

The final package contains `task.toml`, `environment/`, a root instruction
for single-step tasks or declared `steps/<name>/` instructions for
multiple-step tasks, verifier trees, and a provenance `README.md`.
`07_review.json` publishes only candidates whose verifier passed the
too-loose and too-strict review; join `release_candidate_ids` with
`generated_task/manifest.json`.

## Resources

Agent resources live in three trees under `environment/` and are COPY'd into
the image at `/opt/terminaltraj/{docs,scripts,skills}`:

```text
environment/docs/      shared difficulty, Static Checks, Implementation Rubric, taxonomy
environment/scripts/   JSON/handoff validators (phase_contract.py, ...)
environment/skills/    simula-synthesis references + original Harbor examples
```

`simula-synthesis/references/` holds both quality and Harbor file format:
instruction as phenomena, verifier as accept-gate, env/toml customized
to the slot, and package/review validation. Closed vocab and on-disk
alignment are `phase_contract.py`.

Harbor layout validation uses the local `simula-synthesis/references/packaging.md`
protocol plus the Harbor Python library (`TaskPaths` / `TaskConfig`). The
original Harbor examples and task field reference remain available; there is
no Simula wrapper for those APIs.

## Local checks

Use Python 3.11 or newer (the factory image uses Python 3.12).

```bash
python3 environment/scripts/check_contracts.py
python3 environment/scripts/check_contract_regressions.py
python3 tests/check_compose_env.py
python3 environment/scripts/phase_contract.py validate \
  steps/01_seed_gate/workdir/input/target_spec.json
find steps -name test.sh -print0 | xargs -0 -n1 bash -n
```

The factory pins Harbor with Daytona support and includes Compose and Buildx.
Compose automatically loads the factory task's root `.env`; its values override
the host's `DAYTONA_API_KEY` fallback. No `harbor run --env-file` is needed for
this factory credential. A missing `.env` is allowed for CPU-only runs.
Its private DinD service and agent share the project-scoped `/synthesis` volume;
Compose build inputs, runtime bind mounts, and nested job logs use the same paths.
The Docker daemon and workspace are isolated per factory trial.

The static checks do not build the target repository. To exercise local DinD,
Compose builds/binds, and single/multi-step nop (test containers are cleaned up):

```bash
docker build -t simula-v1-check:local environment
python3 tests/check_dind_runtime.py --image simula-v1-check:local
```

The factory requires privileged DinD support. No cloud or model calls are made
by this smoke test. Offline contract regressions stay Harbor-free.
