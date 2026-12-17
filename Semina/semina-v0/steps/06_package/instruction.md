# Phase 06: package

## ROLE

Assemble only one Harbor package per valid candidate, validate its declared layout,
and run nop then oracle against the assembled package. Own
`/synthesis/output/generated_task/manifest.json`.

## BOUNDARIES

- Do not redesign instructions, task manifests, steps, or verifiers.
- Do not modify candidate files; repair defects in packaged copies.
- Do not change a slot's deployment dimensions to bypass a package failure.
- Do not add a Simula wrapper around Harbor APIs or skip required nop or oracle trials.
- Do not weaken `tests/` to make oracle pass. An oracle failure is repaired in
  the packaged `solution/solve.sh` or the assembled environment, then both trials
  are rerun.
- Do not retarget `FROM` onto an image that exists only in this factory. A package
  must build on a clean host. Do not open the seed or copy its files in.

## INPUTS

- `/synthesis/state/03_semina_plan.json`
- `/synthesis/state/01_seed_gate.json`
- `/synthesis/state/04_task_design.json`
- `/synthesis/state/05_verifier.json`
- `/synthesis/output/candidates/<id>/`

The seed gate supplies `seed.content_hash`. Package every valid
candidate in verifier-index order. Read
`/opt/terminaltraj/skills/simula-synthesis/references/packaging.md` for Harbor
validation, nop and oracle execution, GPU configuration, and package repair rules.
Reject a package whose files are byte-identical to the seed fingerprint's
recorded paths. Do not open `/synthesis/input/seed/`.

When oracle fails, the sealed slot in `03_semina_plan.json` (`accept`,
`failure`, `coupling`, `amplifiers`) and `candidate.failure_realization` in
`04_task_design.json` are the repair reference for `solution/solve.sh`.
`accept` is the repair that must pass; `failure.shallow` is the repair that
falls short of it. A slot with no `failure` has no shallow path, so
`coupling` is the repair reference. Read them to fix the script. Do not read
them to change the instruction or the verifier.

## HANDOFF

For each candidate create `/synthesis/output/generated_task/<slug>/` with:

```text
<slug>/task.toml
<slug>/environment/
<slug>/instruction.md       # single-step task
<slug>/solution/solve.sh    # Harbor Oracle entry; executable
<slug>/tests/               # root verifier or shared step verifier
<slug>/steps/<name>/        # multiple-step task: instructions and step tests
<slug>/README.md
```

Use the layout declared by `task.toml`; multiple-step packages need no root
instruction and may use step-specific or shared tests. Write
`generated_task/manifest.json` with `candidate_id`, `path`, `deployment_mode`,
and the seed content hash for every package. Use a unique lowercase
kebab-case slug of at most three words.

## WORK

### Step 01: assemble

Validate the upstream handoffs:

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 01_seed_gate
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 04_task_design
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 05_verifier
```

Initially copy the candidate environment verbatim, with its task manifest,
instructions, reference solution, and verifier trees. Preserve `tests/` and
`steps/` byte-for-byte; only align `[task].name` with the slug if needed.
`solution/solve.sh` starts as that copy and must stay executable, but a later
oracle failure may change it. Do not COPY `solution/` or `tests/` into
`environment/Dockerfile`. Write a short README with candidate id, slug, seed
content hash, and phase provenance. Do not describe the repair `solve.sh`
performs.

### Step 02: validate assembly

Run the assembly check:

```bash
python /opt/terminaltraj/scripts/phase_contract.py check-package \
  /synthesis/state/01_seed_gate.json \
  /synthesis/state/04_task_design.json \
  /synthesis/state/05_verifier.json \
  /synthesis/output/environment \
  /synthesis/output/candidates \
  /synthesis/output/generated_task
```

Fix copy or identity mismatches in the package. Then run the Harbor library
validation defined in `packaging.md` for every manifest entry.

### Step 03: run nop, oracle, and finalize

Run the shared nop procedure, then the oracle procedure, against every assembled
package. Actual `[environment].gpus > 0` requires Daytona and `DAYTONA_API_KEY`;
a missing key, failed trial, or missing reward fails the package. Nop must
return reward `0`. Oracle must return reward `1`.

A nop reward other than `0` is an environment or copy defect: the image did not
build, or the packaged solution leaked into the agent image and a no-op agent
scored above `0`. Repair the assembled environment, then rerun validation, nop,
and oracle.

An oracle reward other than `1` is a reference-solution or environment defect.
Read the sealed slot and `failure_realization`, then repair the packaged
`solution/solve.sh` so it performs the real repair Harbor runs from `/solution/`.
The script must `cd` to the agent workdir before it touches task files, stay
executable, and remain the only file under `solution/`. Do not edit `tests/` or
the instruction to make it pass. Then rerun validation, nop, and oracle, and
repeat until oracle returns `1` and nop still returns `0`.

Retain the candidate contract and manifest order throughout repairs.

A nop build failure is not a reason to shorten the Dockerfile. Keep the
candidate `FROM` line and the environment phase 04 wrote. That environment is
new; it is not a copy of the seed and it must not `COPY` seed files. Do not
retag a local image and use it as the package base, and do not `FROM` a factory
tag such as `suricata-base:02`, `synth-env`, or any other image that will not
exist on a clean sandbox. Those tags are factory cache. If a rebuild fails
because a path already exists inside such an image, restore the self-contained
Dockerfile and build from the original public base; do not delete install or
compile steps to make nop pass here.

## GATE

Finish only when every package has the declared Harbor layout, an executable
`solution/solve.sh`, README, and no extra top-level files; assembly and Harbor
validation succeed; actual nop returns reward `0`; and actual oracle returns
reward `1`. Nop does not run `solve.sh`. Oracle does: Harbor uploads `solution/`
to `/solution/` and executes `solve.sh` from there, then the packaged verifier
must accept that repair. The final assembly check allows environment repairs
and a repaired `solution/solve.sh`, while preserving instructions, tests,
steps, and task configuration. A repair that still passes here is invalid if
the Dockerfile no longer builds without this factory's local images.
