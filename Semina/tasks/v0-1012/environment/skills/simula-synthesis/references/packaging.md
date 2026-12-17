# Packaging and review validation

## Harbor validation

Harbor validates each assembled task with the installed library:

```python
from harbor.models.task.paths import TaskPaths
from harbor.models.task.config import TaskConfig
from harbor.models.task.task import Task

paths = TaskPaths(task_dir)
assert Task.is_valid_dir(task_dir)
TaskConfig.model_validate_toml(paths.config_path.read_text())
```

The Harbor import is required; a missing library fails the phase. Required
content is `task.toml`, `environment/` with Dockerfile or compose, and
instruction/verifier entries at the root for single-step tasks or under
declared `steps/<name>/` for multiple-step tasks. A native step may use a
local verifier or fall back to shared `tests/test.sh`.

## Assembly

Phase 06 assembles, validates, and runs both trials. Copy the candidate environment, instruction,
manifest, `solution/`, tests, and declared steps into one package; write a short
README with candidate id, slug, source URL/commit, and provenance; and write a
manifest with candidate id, package path, deployment mode, and pinned commit.
`solution/solve.sh` is the Harbor Oracle entry and must stay executable. Do not
copy it into the agent image.
Do not copy synthesis state, source checkouts, scratch files, hidden answers,
or `.env`. Use a unique lowercase kebab-case slug of at most three words.
Initially preserve candidate bytes. Fix missing copies and `[task].name`
identity in the package. TOML repairs must preserve the parsed candidate
configuration apart from that name. Nop may require repairs to the assembled
environment, and an oracle failure may require repairs to the packaged
`solution/solve.sh`. The final copy gate allows both while preserving
instructions, tests, steps, and task configuration. A repaired `solve.sh` must
stay executable and remain the only file under `solution/`. Preserve all slot
deployment dimensions.
An environment repair must stay self-contained: keep the candidate `FROM` line
and the pinned source checkout. Do not retag a factory-local image or `FROM` a
tag that exists only on this host (`suricata-base:02`, `synth-env`, or any
other image a clean sandbox cannot pull). A nop pass against such a base is
not a successful package.

## Nop and Oracle

Phase 06 runs both trials for every package, nop first. Phase 07 reruns both
after any package edit:

```bash
harbor run -a nop -p <task-dir> --jobs-dir "$SIMULA_JOBS_DIR"
harbor run -a oracle -p <task-dir> --jobs-dir "$SIMULA_JOBS_DIR"
```

Packages whose actual `[environment].gpus > 0` add `-e daytona` and inherit
`DAYTONA_API_KEY` from the factory environment. Nop reward `0` is the pass: the
image built and a no-op agent did not complete the task. Nop does not run
`solution/solve.sh`; a packaged solution must not make nop score above `0`.
Oracle reward `1` is the pass: Harbor uploads `solution/` and executes
`solve.sh`, then the packaged verifier must accept that repair. Separate mode
does not upload `tests/` into an image built from `tests/Dockerfile`, and it
does not inherit the agent filesystem. A missing `/tests/test.sh` is a
`tests/Dockerfile` `COPY` defect. A grader that cannot see an agent deliverable
is a missing top-level `artifacts` entry, not a reason to copy `tests/` or the
agent tree into `environment/Dockerfile`. See
https://docs.harborframework.com/tasks/separate-verifier. Any exception,
missing reward, nop reward other than `0`, or oracle reward other than `1`
fails the package. Repair within the phase's ownership and rerun both trials
until nop returns `0` and oracle returns `1`.

A nop reward other than `0` is an assembled-environment defect: the image did
not build, or `solution/` leaked into the agent image. Repair the environment
and rerun both trials.

An oracle reward other than `1` is a reference-solution or environment defect.
Phase 06 may read the sealed slot (`accept`, `failure`, `coupling`,
`amplifiers`) and `failure_realization` and repair the packaged
`solution/solve.sh`. Harbor uploads `solution/` to `/solution/` and executes
`solve.sh` from there, so the script must `cd` to the agent workdir before it
touches task files. Do not change the instruction or `tests/` to make oracle
pass, and do not stop at the shallow green path the slot names. Rerun
validation, nop, and oracle after every such repair.

A build failure is not fixed by
deleting the source checkout or compile steps, or by basing the package on an
image already built in this factory. Restore the self-contained Dockerfile and
rebuild from the candidate base. A missing GPU key is a failure, not a skipped
trial. Keep the key in the factory environment; do not copy `.env` into an
image or package.

## Independent reviews

Phase 07 spawns two read-only reviewers per candidate. Run the initial pair
in parallel when capacity permits; bound concurrent candidates. Give each
the actual package and its assigned documents under `/opt/terminaltraj/docs/`:

- Static Review Agent: `static-checks.md` (Static Checks).
- Implementation Review Agent: `task-implementation.toml` (Implementation Rubric),
  `taxonomy.md` for category/subcategory, and `difficulty.md` for
  advisory context.

Start each with independent context limited to this assignment. Reviewers
may parse files and check syntax, but cannot execute package code, calibrate,
run nop or oracle, edit files, or decide publication. Keep the package unchanged until
both reports finish. Each enumerates all named checks in its assigned source
and returns `name`, `outcome` (`pass`, `fail`, `not_applicable`), `path`, and
`reason`. N/A must cite the applicability rule; missing reports, omitted
criteria, and failed agent runs are incomplete reviews.

Use the documented applicability rules: canary absence is acceptable;
separate-verifier checks and `artifact_efficiency` apply to separate mode;
trial-network and baked-tooling checks apply to every package. Apply the local
checks and rubric; skip Agent Trials, Cheat, Fortify, AI detection, and Docker
Build. Oracle is not a skipped review: the main agent runs `harbor run -a oracle`.

`difficult` and `essential_difficulty` retain honest outcomes with
`advisory: true`. Difficulty alone cannot cause rejection, repair, relabeling,
or `rubric_ok=false`, including through another criterion. Correctness,
fairness, alignment, security, resource, and validity defects remain blocking.

## Repair and re-review

The main agent alone merges findings, repairs packages, reruns nop and oracle,
writes review state, and decides publication. A blocking defect is repaired in
the packaged task with the smallest change: environment, tests, or
`solution/solve.sh`. Edit root or step instructions only for shape defects:
headings, absolute paths, or timeout suffix. Preserve the goal. Do not weaken
the verifier to make a wrong repair pass, and do not treat `solve.sh` as the
spec. Too-loose or too-strict findings need the smallest assertion edit in the
selected test tree.

`harbor run -a oracle` is the positive case and `harbor run -a nop` is the
no-op case. Do not substitute a manual run of `solve.sh`. After every package
edit, obtain affected re-review, then rerun both trials. Nop must return `0`
and oracle must return `1`; anything else requires another repair and another
pair of trials.

After an edit, ask affected reviewers to inspect current files with a concise
change summary. Shape fixes need static re-review; assertion or `solve.sh`
changes need implementation re-review and affected static checks; environment,
manifest, or deployment changes need both. Use both when impact is uncertain.
Retain
unaffected findings so final reports remain complete. Repeat this process for
edits arising from calibration or nop, and validate the final package before
publication. Store reports in `07_review.json`; `release_candidate_ids` joins
`generated_task/manifest.json` without a separate release manifest.

Harbor layout examples:
https://github.com/harbor-framework/harbor/tree/main/examples/tasks.
